import { useEffect, useRef, useState } from 'react';

function useWebSocket(url) {
  const [messages, setMessages] = useState([]);
  const webSocketRef = useRef(null);

  useEffect(() => {
    const wsUrl = (() => {
      const base = import.meta.env.VITE_WS_URL;
      if (url.startsWith('ws://') || url.startsWith('wss://')) return url;
      if (base) return `${base}${url}`;
      const host = window.location.hostname || 'localhost';
      const port = import.meta.env.VITE_API_PORT || '8000';
      const proto = window.location.protocol === 'https:' ? 'wss' : 'ws';
      return `${proto}://${host}:${port}${url}`;
    })();
    const ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      console.log('WebSocket connected:', wsUrl);
    };

    ws.onmessage = (event) => {
      const message = event.data;
      setMessages(prev => [...prev, message]);
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    ws.onclose = () => {
      console.log('WebSocket closed');
    };

    webSocketRef.current = ws;

    return () => {
      if (webSocketRef.current) {
        webSocketRef.current.close();
      }
    };
  }, [url]);

  return messages;
}

export default useWebSocket;
