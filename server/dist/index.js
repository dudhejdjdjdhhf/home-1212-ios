process.env.NODE_TLS_REJECT_UNAUTHORIZED = "0";
import Fastify from 'fastify';
import cors from '@fastify/cors';
import websocket from '@fastify/websocket';
import { config } from './config/env.js';
import { authRoutes } from './routes/auth.js';
import { chatRoutes } from './routes/chat.js';
import { chatWebSocket } from './ws/chat.js';
const app = Fastify({
    logger: true,
});
async function main() {
    await app.register(cors, {
        origin: true,
        credentials: true,
    });
    await app.register(websocket);
    // 注册路由
    await app.register(authRoutes, { prefix: '/api/auth' });
    await app.register(chatRoutes, { prefix: '/api' });
    await app.register(chatWebSocket);
    app.get('/health', async () => {
        return { status: 'ok', timestamp: new Date().toISOString() };
    });
    try {
        await app.listen({ port: config.port, host: config.host });
        console.log(`🚀 1212 Server running on http://${config.host}:${config.port}`);
    }
    catch (err) {
        app.log.error(err);
        process.exit(1);
    }
}
main();
