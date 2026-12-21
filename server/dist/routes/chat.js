import { db } from '../db/index.js';
import { conversations, messages, memories, systemSettings } from '../db/schema.js';
import { eq, desc } from 'drizzle-orm';
import { authenticate } from '../middleware/auth.js';
export async function chatRoutes(app) {
    app.addHook('preHandler', authenticate);
    // 会话列表
    app.get('/conversations', async (req) => {
        const userId = req.user.userId;
        return await db.select().from(conversations)
            .where(eq(conversations.userId, userId))
            .orderBy(desc(conversations.updatedAt));
    });
    // 创建新会话
    app.post('/conversations', async (req) => {
        const userId = req.user.userId;
        const { title } = req.body;
        const [conv] = await db.insert(conversations).values({
            userId,
            title: title || '新的温存',
        }).returning();
        return conv;
    });
    // 获取会话消息
    app.get('/conversations/:id/messages', async (req, reply) => {
        const { id } = req.params;
        const list = await db.select().from(messages)
            .where(eq(messages.conversationId, id))
            .orderBy(messages.createdAt);
        return list;
    });
    // 记忆管理
    app.get('/memories', async (req) => {
        const userId = req.user.userId;
        return await db.select().from(memories).where(eq(memories.userId, userId));
    });
    app.post('/memories', async (req) => {
        const userId = req.user.userId;
        const { key, content, category } = req.body;
        const [mem] = await db.insert(memories).values({
            userId,
            key,
            content,
            category: category || 'fact',
        }).returning();
        return mem;
    });
    // 系统模型设置
    app.get('/settings', async (req) => {
        const userId = req.user.userId;
        const [settings] = await db.select().from(systemSettings).where(eq(systemSettings.userId, userId)).limit(1);
        return settings || {};
    });
    app.post('/settings', async (req) => {
        const userId = req.user.userId;
        const { currentModel, providerEndpoint, providerApiKey } = req.body;
        const existing = await db.select().from(systemSettings).where(eq(systemSettings.userId, userId)).limit(1);
        if (existing.length > 0) {
            const [updated] = await db.update(systemSettings)
                .set({ currentModel, providerEndpoint, providerApiKey, updatedAt: new Date() })
                .where(eq(systemSettings.userId, userId))
                .returning();
            return updated;
        }
        else {
            const [inserted] = await db.insert(systemSettings).values({
                userId,
                currentModel,
                providerEndpoint,
                providerApiKey,
            }).returning();
            return inserted;
        }
    });
}
