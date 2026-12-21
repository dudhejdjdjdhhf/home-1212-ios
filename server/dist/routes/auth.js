import bcrypt from 'bcryptjs';
import { db } from '../db/index.js';
import { users } from '../db/schema.js';
import { eq } from 'drizzle-orm';
import { generateToken } from '../utils/jwt.js';
export async function authRoutes(app) {
    app.post('/register', async (req, reply) => {
        const { username, password, nickname } = req.body;
        if (!username || !password) {
            return reply.status(400).send({ error: '用户名和密码必填' });
        }
        const existing = await db.select().from(users).where(eq(users.username, username)).limit(1);
        if (existing.length > 0) {
            return reply.status(400).send({ error: '用户名已存在' });
        }
        const passwordHash = await bcrypt.hash(password, 10);
        const [user] = await db.insert(users).values({
            username,
            passwordHash,
            nickname: nickname || '小乖',
        }).returning();
        const token = generateToken({ userId: user.id, username: user.username });
        return { token, user: { id: user.id, username: user.username, nickname: user.nickname } };
    });
    app.post('/login', async (req, reply) => {
        const { username, password } = req.body;
        const [user] = await db.select().from(users).where(eq(users.username, username)).limit(1);
        if (!user) {
            return reply.status(401).send({ error: '用户名或密码错误' });
        }
        const isValid = await bcrypt.compare(password, user.passwordHash);
        if (!isValid) {
            return reply.status(401).send({ error: '用户名或密码错误' });
        }
        const token = generateToken({ userId: user.id, username: user.username });
        return { token, user: { id: user.id, username: user.username, nickname: user.nickname } };
    });
}
