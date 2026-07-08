"""
Business Brain — AI Orchestrator
Manages conversation history, context retrieval, tool-call loop, and SSE streaming.

Modes:
  - gemini: Google Gemini 1.5 Pro with function calling
  - openai: OpenAI GPT-4o with function calling
  - simulation: Rule-based heuristic responses (no API key needed)
"""
from __future__ import annotations

import asyncio
import json
from typing import AsyncGenerator

from config import settings
from app.services.ai.rag_pipeline import similarity_search, generate_embedding
from app.services.mcp.server import execute_tool, get_tool_definitions

SYSTEM_PROMPT = """You are Business Brain, an AI Chief Operating Officer (COO) for a small business.
You have access to real-time business data through your tools.
Always:
- Be concise, data-driven, and actionable.
- Use currency formatting and percentages where appropriate.
- Proactively flag risks (low stock, fraud, margin compression).
- When uncertain, call a tool rather than guessing.
- Format complex outputs as markdown tables.

Available tools: sales_tool, inventory_tool, invoice_tool, purchase_tool, whatsapp_tool, analytics_tool, report_tool, fraud_tool.
"""


async def stream_response(
    message: str,
    business_id: str,
    conversation_history: list[dict],
) -> AsyncGenerator[str, None]:
    """
    Main entry point for the AI COO chat.
    Yields SSE-compatible text chunks.
    """
    mode = settings.ai_mode

    if mode == "gemini":
        async for chunk in _gemini_stream(message, business_id, conversation_history):
            yield chunk
    elif mode == "openai":
        async for chunk in _openai_stream(message, business_id, conversation_history):
            yield chunk
    else:
        async for chunk in _simulation_stream(message, business_id):
            yield chunk


# ── Gemini ────────────────────────────────────────────────────────────────────
async def _gemini_stream(
    message: str,
    business_id: str,
    history: list[dict],
) -> AsyncGenerator[str, None]:
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)

        # RAG context
        context_docs = await similarity_search(message, business_id, top_k=3)
        context = "\n".join(f"[Context] {d['content']}" for d in context_docs if d.get("content"))

        tools = get_tool_definitions()
        model = genai.GenerativeModel(
            "gemini-1.5-pro",
            system_instruction=SYSTEM_PROMPT + (f"\n\nRAG Context:\n{context}" if context else ""),
            tools=tools,
        )

        chat_history = [
            {"role": h["role"], "parts": [h["content"]]}
            for h in history[-10:]
            if h["role"] in ("user", "model")
        ]

        chat = model.start_chat(history=chat_history)

        # Tool-call loop
        max_iterations = 5
        current_message = message
        for _ in range(max_iterations):
            response = await asyncio.to_thread(chat.send_message, current_message)
            part = response.candidates[0].content.parts[0]

            if hasattr(part, "function_call") and part.function_call.name:
                fc = part.function_call
                tool_result = execute_tool(fc.name, dict(fc.args), business_id)
                current_message = genai.protos.Content(
                    parts=[genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=fc.name,
                            response={"result": tool_result},
                        )
                    )]
                )
            else:
                # Final text response — stream word by word
                text = part.text or ""
                for word in text.split(" "):
                    yield word + " "
                    await asyncio.sleep(0.02)
                return

        yield "[Error: Tool call loop exceeded max iterations]"

    except Exception as e:
        yield f"[Gemini error: {e}]"
        async for chunk in _simulation_stream(message, business_id):
            yield chunk


# ── OpenAI ────────────────────────────────────────────────────────────────────
async def _openai_stream(
    message: str,
    business_id: str,
    history: list[dict],
) -> AsyncGenerator[str, None]:
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        context_docs = await similarity_search(message, business_id, top_k=3)
        context = "\n".join(f"[Context] {d['content']}" for d in context_docs if d.get("content"))

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT + (f"\n\nRAG Context:\n{context}" if context else "")},
            *[{"role": h["role"], "content": h["content"]} for h in history[-10:]],
            {"role": "user", "content": message},
        ]

        tools = [{"type": "function", "function": t} for t in get_tool_definitions()]

        # Tool-call loop
        max_iterations = 5
        for _ in range(max_iterations):
            response = await client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                tools=tools,
                tool_choice="auto",
                stream=False,
            )
            msg = response.choices[0].message

            if msg.tool_calls:
                messages.append(msg.model_dump())
                for tc in msg.tool_calls:
                    args = json.loads(tc.function.arguments)
                    result = execute_tool(tc.function.name, args, business_id)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": json.dumps(result),
                    })
            else:
                text = msg.content or ""
                for word in text.split(" "):
                    yield word + " "
                    await asyncio.sleep(0.02)
                return

        yield "[Error: Tool loop exceeded max iterations]"

    except Exception as e:
        yield f"[OpenAI error: {e}]"
        async for chunk in _simulation_stream(message, business_id):
            yield chunk



# ── Simulation Mode ───────────────────────────────────────────────────────────
def _parse_days(msg_lower: str) -> tuple[int, str]:
    """Parse time references from a natural language query into (days, label)."""
    if any(k in msg_lower for k in ["today", "this day", "24 hour", "24hr"]):
        return 1, "Today"
    if any(k in msg_lower for k in ["yesterday"]):
        return 2, "Yesterday"
    if any(k in msg_lower for k in ["this week", "past week", "last 7", "7 days", "week"]):
        return 7, "Last 7 Days"
    if any(k in msg_lower for k in ["this month", "past month", "last 30", "30 days", "month"]):
        return 30, "Last 30 Days"
    if any(k in msg_lower for k in ["quarter", "last 90", "90 days", "3 month"]):
        return 90, "Last 90 Days"
    if any(k in msg_lower for k in ["this year", "past year", "last year", "annual", "365", "start", "all time", "beginning", "from the start", "whole"]):
        return 365, "All Time"
    return 30, "Last 30 Days"  # default


def _is_advisory(msg_lower: str) -> bool:
    """Detect if the user is asking for advice/recommendations rather than raw data."""
    advisory_phrases = [
        "how can", "how do", "how should", "how to",
        "what can", "what should", "what would",
        "improve", "increase", "boost", "grow", "optimize", "maximise", "maximize",
        "reduce", "cut", "lower", "decrease",
        "suggest", "recommend", "advice", "tips", "strategy", "strategies",
        "help me", "best way", "ways to",
    ]
    return any(phrase in msg_lower for phrase in advisory_phrases)


def _is_specific_date(msg_lower: str) -> bool:
    """Detect if the user is asking about a specific calendar date."""
    import re
    # matches patterns like 6/7/2026, 07-06-2026, june 7, etc.
    date_patterns = [r"\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}", r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{1,2}"]
    return any(re.search(p, msg_lower) for p in date_patterns)


async def _simulation_stream(
    message: str,
    business_id: str,
) -> AsyncGenerator[str, None]:
    """
    Smart natural language router for AI COO simulation mode.
    Handles a wide variety of business questions without an API key.
    """
    msg_lower = message.lower()
    days, period_str = _parse_days(msg_lower)

    # ── SPECIFIC DATE query (e.g. "profit on 6/7/2026") ────────────────────────
    if _is_specific_date(msg_lower):
        import re
        date_match = re.search(r"(\d{1,2})[/\-](\d{1,2})[/\-](\d{2,4})", msg_lower)
        date_label = date_match.group(0) if date_match else "that date"
        tool_result = execute_tool("analytics_tool", {"days": 1}, business_id)
        response = f"**📊 Data for {date_label}:**\n\n"
        response += f"*Note: I can only show the most recent day's data in simulation mode. For historical date lookups, connect a live AI model.*\n\n"
        response += f"- Revenue: **${tool_result['current_revenue']:,.2f}**\n"
        response += f"- Expenses: **${tool_result['current_expenses']:,.2f}**\n"
        response += f"- Gross Profit: **${tool_result['current_profit']:,.2f}**\n"
        response += f"- Gross Margin: **{tool_result['gross_margin_pct']}%**\n"

    # ── ADVISORY / IMPROVEMENT queries ───────────────────────────────────────
    elif _is_advisory(msg_lower):
        # Pull live data to ground the advice
        analytics = execute_tool("analytics_tool", {"days": 30}, business_id)
        sales = execute_tool("sales_tool", {"days": 30}, business_id)
        inv = execute_tool("inventory_tool", {}, business_id)
        fraud = execute_tool("fraud_tool", {}, business_id)

        margin = analytics["gross_margin_pct"]
        low_items = [i for i in inv.get("inventory", []) if i["status"] != "ok"]
        fraud_open = fraud["open_flags"]

        if any(k in msg_lower for k in ["profit", "margin", "revenue", "sales", "income", "earn", "grow", "business"]):
            response = f"**💡 Profit Improvement Recommendations (based on your data):**\n\n"
            response += f"*Current Margin: {margin}% | Revenue: ${analytics['current_revenue']:,.2f} | Expenses: ${analytics['current_expenses']:,.2f}*\n\n"

            response += "**1. 📦 Fix Stock Issues First**\n"
            if low_items:
                response += f"   You have **{len(low_items)} items** low or out of stock — stockouts directly kill revenue.\n"
                crits = [i['name'] for i in low_items[:3]]
                response += f"   Reorder immediately: **{', '.join(crits)}**\n\n"
            else:
                response += f"   ✅ Stock levels are healthy — no missed sales here.\n\n"

            response += "**2. 💸 Reduce Your Expenses**\n"
            if analytics["current_expenses"] > 0:
                expense_ratio = analytics["current_expenses"] / analytics["current_revenue"] * 100 if analytics["current_revenue"] else 0
                response += f"   Expenses are **{expense_ratio:.0f}%** of revenue. Review recurring costs and negotiate with suppliers.\n\n"

            response += "**3. 🏆 Push Your Top Sellers**\n"
            if sales.get("top_products"):
                top = sales["top_products"][0]
                response += f"   **{top['name']}** is your #1 seller. Consider bundling it, running promotions, or increasing its price by 5-10%.\n\n"

            response += "**4. 🎯 Increase Average Order Value**\n"
            response += f"   Current avg order: **${sales['avg_order_value']:,.2f}**. Offer upsells, bundles, or minimum order discounts.\n\n"

            if margin < 20:
                response += "**5. ⚠️ Urgent: Review Your Pricing**\n"
                response += f"   A {margin}% margin is dangerously low. Re-examine your cost-price ratios and consider a price increase.\n\n"
            elif margin > 50:
                response += "**5. 🚀 Reinvest Your Strong Margins**\n"
                response += f"   {margin}% margin is excellent! Invest in marketing or expand inventory to scale further.\n\n"

            if fraud_open > 0:
                response += f"**6. 🚨 Resolve {fraud_open} Fraud Flag(s)**\n"
                response += f"   Open fraud flags mean potential revenue leakage. Review them in the Fraud Alerts section.\n"

        elif any(k in msg_lower for k in ["cost", "expense", "spending", "reduce", "cut", "lower"]):
            response = "**✂️ Cost Reduction Strategies:**\n\n"
            response += f"Current monthly expenses: **${analytics['current_expenses']:,.2f}**\n\n"
            response += "1. **Negotiate with suppliers** — Ask for bulk discounts or longer payment terms.\n"
            response += "2. **Review subscriptions** — Audit all recurring software and service costs.\n"
            response += "3. **Reduce stockouts** — Over-ordering idle inventory ties up cash.\n"
            response += "4. **Automate manual tasks** — Reduce labor costs with automation where possible.\n"
            response += "5. **Track every invoice** — Flag unexpected vendor charges automatically (use the Invoices section).\n"

        elif any(k in msg_lower for k in ["stock", "inventory", "reorder"]):
            response = "**📦 Inventory Optimization Tips:**\n\n"
            response += "1. **Set reorder points** — Automate alerts at 20% of max stock to avoid stockouts.\n"
            response += "2. **Track velocity** — Focus restocking on fast-moving items first.\n"
            response += "3. **Reduce slow movers** — Bundle or discount items that haven't sold in 60+ days.\n"
            response += "4. **Negotiate lead times** — Work with suppliers to reduce delivery delays.\n"

        else:
            response = "**💡 General Business Improvement Tips:**\n\n"
            response += "1. **Review your P&L weekly** — Ask me *'show this week's analytics'* regularly.\n"
            response += "2. **Monitor inventory alerts** — Ask me *'what is low in stock?'* daily.\n"
            response += "3. **Watch fraud flags** — Ask me *'any suspicious transactions?'* each week.\n"
            response += "4. **Track customer sentiment** — Ask me *'what is customer sentiment?'* to gauge satisfaction.\n"
            response += "5. **Act on top sellers** — Ask me *'what are my top products this month?'* and invest there.\n"

    # ── INVENTORY queries ─────────────────────────────────────────────────────
    elif any(k in msg_lower for k in ["stock", "inventory", "stockout", "reorder", "out of", "running low", "units left", "quantity", "how many", "low stock"]):
        tool_result = execute_tool("inventory_tool", {}, business_id)
        items = tool_result.get("inventory", [])

        if any(k in msg_lower for k in ["low", "alert", "critical", "reorder", "running", "stockout", "out of"]):
            low = [i for i in items if i["status"] != "ok"]
            if low:
                response = f"**📦 Inventory Alert — {len(low)} item(s) need attention:**\n\n"
                for item in low[:8]:
                    status_label = "🔴 Critical" if item["status"] == "critical" else "🟡 Low"
                    response += f"- **{item['name']}** `{item['sku']}`: **{item['stock']} units** ({status_label})"
                    if item.get("days_until_stockout"):
                        response += f" — Stockout in ~**{item['days_until_stockout']} days**"
                    elif item["stock"] <= 0:
                        response += " — **Already out of stock!**"
                    response += "\n"
                response += f"\n> {len([i for i in items if i['status'] == 'ok'])} other SKUs are healthy."
            else:
                response = f"✅ **All {len(items)} SKUs are healthy.** No reorder actions needed right now."

        elif any(k in msg_lower for k in ["how many", "how much", "quantity", "units", "all stock"]):
            response = f"**📦 Full Stock Overview ({len(items)} SKUs):**\n\n"
            response += "| SKU | Product | On Hand | Status |\n"
            response += "|-----|---------|---------|--------|\n"
            for item in items[:10]:
                icon = "🔴" if item["status"] == "critical" else "🟡" if item["status"] == "low" else "🟢"
                response += f"| `{item['sku']}` | {item['name']} | **{item['stock']}** | {icon} {item['status'].capitalize()} |\n"
            if len(items) > 10:
                response += f"\n_...and {len(items) - 10} more SKUs._"
        else:
            total_skus = len(items)
            ok = len([i for i in items if i["status"] == "ok"])
            low = len([i for i in items if i["status"] == "low"])
            critical = len([i for i in items if i["status"] == "critical"])
            response = f"**📦 Inventory Summary:**\n\n"
            response += f"- Total SKUs tracked: **{total_skus}**\n"
            response += f"- 🟢 Healthy: **{ok}** | 🟡 Low: **{low}** | 🔴 Critical: **{critical}**\n"
            if critical > 0:
                crits = [i for i in items if i["status"] == "critical"][:3]
                response += f"\n**Critical items:** " + ", ".join(f"**{i['name']}** ({i['stock']} left)" for i in crits)

    # ── FRAUD queries ─────────────────────────────────────────────────────────
    elif any(k in msg_lower for k in ["fraud", "suspicious", "flag", "anomal", "unusual", "cheat"]):
        tool_result = execute_tool("fraud_tool", {}, business_id)
        if tool_result["open_flags"] > 0:
            response = f"**🚨 {tool_result['open_flags']} Open Fraud Flag(s) Detected:**\n\n"
            for f in tool_result["flags"][:5]:
                confidence_bar = "🔴" if f["confidence"] > 0.8 else "🟡" if f["confidence"] > 0.5 else "🟢"
                response += f"- {confidence_bar} **{f['type']}** (confidence: {f['confidence']:.0%})\n"
                response += f"  > {f['explanation']}\n\n"
            response += "\n💡 *Tip: Review these in the **Fraud Alerts** section for details.*"
        else:
            response = "✅ **No open fraud flags detected.** Your transactions look clean right now."

    # ── WHATSAPP / CUSTOMER queries ───────────────────────────────────────────
    elif any(k in msg_lower for k in ["whatsapp", "customer", "message", "sentiment", "order intent", "chat", "buyer"]):
        tool_result = execute_tool("whatsapp_tool", {}, business_id)
        response = f"**💬 Customer Intelligence (WhatsApp):**\n\n"
        response += f"- Messages Analysed: **{tool_result['total_messages']}**\n"

        sentiment = tool_result.get("sentiment_distribution", {})
        if sentiment:
            total_s = sum(sentiment.values())
            response += "- Sentiment Breakdown:\n"
            for s, count in sentiment.items():
                pct = count / total_s * 100 if total_s else 0
                icon = "😊" if s == "positive" else "😠" if s == "negative" else "😐"
                response += f"  - {icon} {s.capitalize()}: **{pct:.0f}%** ({count} messages)\n"

        intents = tool_result.get("intent_distribution", {})
        if intents:
            response += "- Intent Breakdown: "
            response += ", ".join(f"**{k}**: {v}" for k, v in intents.items()) + "\n"

        orders = tool_result.get("recent_orders", [])
        if orders:
            response += f"\n**🛒 Recent Order Requests ({len(orders)}):**\n"
            for o in orders[:3]:
                response += f"- **{o['sender']}**: \"{o['content'][:120]}...\"\n"

    # ── INVOICE / VENDOR queries ───────────────────────────────────────────────
    elif any(k in msg_lower for k in ["invoice", "bill", "vendor", "supplier spend", "payable"]):
        tool_result = execute_tool("invoice_tool", {"days": days}, business_id)
        response = f"**🧾 Invoice Summary ({period_str}):**\n\n"
        response += f"- Total Invoices: **{tool_result['invoice_count']}**\n"
        response += f"- Total Spend: **${tool_result['total_spend']:,.2f}**\n"
        response += f"- Flagged for Review: **{tool_result['flagged_count']}**\n"
        if tool_result["invoice_count"] > 0:
            avg = tool_result['total_spend'] / tool_result['invoice_count']
            response += f"- Avg Invoice Value: **${avg:,.2f}**\n"
        if tool_result.get("invoices"):
            response += "\n**Recent Invoices:**\n"
            for inv in tool_result["invoices"][:5]:
                flag_icon = "🚩" if inv["flagged"] else "✅"
                response += f"- {flag_icon} **{inv['vendor'] or 'Unknown Vendor'}** — ${inv['amount']:,.2f}\n"

    # ── PURCHASE queries ───────────────────────────────────────────────────────
    elif any(k in msg_lower for k in ["purchase", "procurement", "buying", "ordered from", "purchase order", "po "]):
        tool_result = execute_tool("purchase_tool", {"days": days}, business_id)
        response = f"**🛒 Purchase Summary ({period_str}):**\n\n"
        response += f"- Total Purchase Orders: **{tool_result['purchase_count']}**\n"
        response += f"- Total Spend: **${tool_result['total_spend']:,.2f}**\n"
        if tool_result["purchase_count"] > 0:
            avg = tool_result['total_spend'] / tool_result['purchase_count']
            response += f"- Avg Purchase Value: **${avg:,.2f}**\n"

    # ── EXECUTIVE REPORT ───────────────────────────────────────────────────────
    elif any(k in msg_lower for k in ["report", "summary", "executive", "brief me", "overview", "digest"]):
        sales = execute_tool("sales_tool", {"days": days}, business_id)
        analytics = execute_tool("analytics_tool", {"days": days}, business_id)
        inv = execute_tool("inventory_tool", {}, business_id)
        fraud = execute_tool("fraud_tool", {}, business_id)

        low_items = [i for i in inv.get("inventory", []) if i["status"] != "ok"]
        response = f"**📋 Executive Summary — {period_str}**\n\n"
        response += f"**Revenue & Profit:**\n"
        response += f"- 💰 Revenue: **${analytics['current_revenue']:,.2f}** ({analytics['revenue_delta_pct']:+.1f}% vs prior period)\n"
        response += f"- 📉 Expenses: **${analytics['current_expenses']:,.2f}**\n"
        response += f"- ✅ Gross Profit: **${analytics['current_profit']:,.2f}** (Margin: {analytics['gross_margin_pct']}%)\n\n"
        response += f"**Sales Activity:**\n"
        response += f"- Orders: **{sales['order_count']}** | Avg Value: **${sales['avg_order_value']:,.2f}**\n"
        if sales.get("top_products"):
            response += f"- Top Seller: **{sales['top_products'][0]['name']}** (${sales['top_products'][0]['revenue']:,.2f})\n"
        response += f"\n**Operations:**\n"
        response += f"- Inventory: **{inv['total_skus']} SKUs** | ⚠️ {len(low_items)} need attention\n"
        response += f"- Fraud Flags: **{fraud['open_flags']} open**\n"

    # ── SALES / REVENUE / ORDERS ───────────────────────────────────────────────
    elif any(k in msg_lower for k in ["revenue", "sales", "orders", "sold", "selling", "income", "earnings"]):
        tool_result = execute_tool("sales_tool", {"days": days}, business_id)
        response = f"**💰 Sales Summary ({period_str}):**\n\n"
        response += f"- Total Revenue: **${tool_result['total_revenue']:,.2f}**\n"
        response += f"- Orders Placed: **{tool_result['order_count']}**\n"
        response += f"- Avg Order Value: **${tool_result['avg_order_value']:,.2f}**\n"
        if tool_result.get("top_products"):
            response += "\n**🏆 Top Selling Products:**\n"
            for i, p in enumerate(tool_result["top_products"][:5], 1):
                response += f"  {i}. **{p['name']}** — {p['units_sold']} units sold (${p['revenue']:,.2f})\n"

    # ── PROFIT / MARGIN / P&L / ANALYTICS ────────────────────────────────────
    elif any(k in msg_lower for k in ["profit", "margin", "p&l", "expenses", "analytics", "finance", "financial", "cost", "spending", "loss"]):
        tool_result = execute_tool("analytics_tool", {"days": days}, business_id)
        response = f"**📊 P&L Analytics ({period_str}):**\n\n"
        response += f"- Revenue: **${tool_result['current_revenue']:,.2f}** ({tool_result['revenue_delta_pct']:+.1f}% vs prior period)\n"
        response += f"- Expenses: **${tool_result['current_expenses']:,.2f}**\n"
        response += f"- Gross Profit: **${tool_result['current_profit']:,.2f}**\n"
        response += f"- Gross Margin: **{tool_result['gross_margin_pct']}%**\n"

        # Add insight
        if tool_result['gross_margin_pct'] < 20:
            response += "\n⚠️ **Alert:** Gross margin is below 20%. Consider reviewing pricing or cutting costs."
        elif tool_result['gross_margin_pct'] > 50:
            response += "\n🎉 **Excellent** margin! Business is highly profitable."
        else:
            response += f"\n💡 Margin is **healthy**. Previous period profit delta: {tool_result['profit_delta_pct']:+.1f}%."

    # ── GREETING / GENERAL HELP ────────────────────────────────────────────────
    else:
        response = (
            "👋 Hello! I'm your **Business Brain AI COO**. Ask me anything about your business:\n\n"
            "| Topic | Example Questions |\n"
            "|-------|------------------|\n"
            "| 📦 **Inventory** | *What's low in stock?*, *How many units of X left?* |\n"
            "| 💰 **Sales** | *What's my revenue today?*, *Top sellers this week?* |\n"
            "| 📊 **P&L / Analytics** | *What's my profit this month?*, *Show margins* |\n"
            "| 🧾 **Invoices** | *Any flagged invoices?*, *Total vendor spend?* |\n"
            "| 🚨 **Fraud** | *Any suspicious transactions?*, *Show fraud flags* |\n"
            "| 💬 **WhatsApp** | *Customer sentiment?*, *Any order requests?* |\n"
            "| 📋 **Reports** | *Give me an executive summary*, *Weekly report* |\n\n"
            "You can also ask time-specific questions like *\"profit for today\"*, *\"sales this week\"*, or *\"revenue from the start\"*."
        )

    # Stream word by word
    for word in response.split(" "):
        yield word + " "
        await asyncio.sleep(0.03)

