import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig, loadEnv } from 'vite';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '');
  const phpTarget = env.VITE_PHP_TARGET || 'http://127.0.0.1/floating_flavors_api';
  const chatbotTarget = env.VITE_CHATBOT_TARGET || 'http://127.0.0.1:8000';

  return {
    plugins: [react(), tailwindcss()],
    server: {
      proxy: {
        '/api': {
          target: phpTarget,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, ''),
          configure: (proxy) => {
            proxy.on('proxyReq', (proxyReq, req) => {
              const auth = req.headers.authorization;
              if (auth) {
                proxyReq.removeHeader('authorization');
                proxyReq.setHeader('Authorization', Array.isArray(auth) ? auth[0] : auth);
              }
            });
          },
        },
        '/chatbot': {
          target: chatbotTarget,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/chatbot/, ''),
        },
      },
    },
  };
});
