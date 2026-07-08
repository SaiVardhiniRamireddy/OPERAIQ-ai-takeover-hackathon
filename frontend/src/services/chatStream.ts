export const askAIChat = (message: string, onChunk: (chunk: string) => void, onComplete: (full: string) => void, onError: (err: string) => void) => {
  const token = localStorage.getItem('access_token');
  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1';
  const url = `${baseUrl}/chat/ask?message=${encodeURIComponent(message)}`;
  
  // We can't easily pass Authorization headers in standard EventSource.
  // Workaround: fetch with streaming.
  
  const abortController = new AbortController();

  fetch(url, {
    headers: { 'Authorization': `Bearer ${token}` },
    signal: abortController.signal
  })
  .then(async (response) => {
    if (!response.ok) throw new Error('Network response was not ok');
    if (!response.body) throw new Error('ReadableStream not supported');

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      
      buffer += decoder.decode(value, { stream: true });
      
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6));
            if (data.chunk) {
              onChunk(data.chunk);
            } else if (data.done) {
              onComplete(data.total);
            } else if (data.error) {
              onError(data.error);
            }
          } catch (e) {
            console.error('SSE parse error:', e);
          }
        }
      }
    }
  })
  .catch(err => {
    if (err.name !== 'AbortError') onError(err.message);
  });

  return abortController;
};
