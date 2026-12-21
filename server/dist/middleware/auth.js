import { verifyToken } from '../utils/jwt.js';
export async function authenticate(request, reply) {
    const authHeader = request.headers.authorization;
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
        return reply.status(401).send({ error: '未授权，请先登录' });
    }
    const token = authHeader.substring(7);
    const payload = verifyToken(token);
    if (!payload) {
        return reply.status(401).send({ error: '凭证无效或已过期' });
    }
    request.user = payload;
}
