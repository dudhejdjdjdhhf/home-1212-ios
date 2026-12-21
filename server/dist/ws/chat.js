import { db } from '../db/index.js';
import { messages, systemSettings } from '../db/schema.js';
import { eq } from 'drizzle-orm';
import { streamChat } from '../services/llm.js';
import { saveMemoryEmbedding } from '../services/rag.js';
import { verifyToken } from '../utils/jwt.js';
const activeConnections = new Map();
export async function chatWebSocket(app) {
    app.get('/ws/chat', { websocket: true }, (connection, req) => {
        const ws = connection.socket || connection;
        let userId = null;
        let connKey = '';
        let currentAbortController = null;
        ws.on('message', async (rawMsg) => {
            try {
                const data = JSON.parse(rawMsg.toString());
                // 鉴权
                if (data.type === 'auth') {
                    const payload = verifyToken(data.token);
                    if (!payload) {
                        ws.send(JSON.stringify({ type: 'error', message: 'Token 无效' }));
                        ws.close();
                        return;
                    }
                    userId = payload.userId;
                    connKey = `${userId}_${Date.now()}`;
                    activeConnections.set(connKey, { ws, userId, currentAbortController: null });
                    ws.send(JSON.stringify({ type: 'authenticated', userId }));
                    return;
                }
                if (!userId) {
                    ws.send(JSON.stringify({ type: 'error', message: '请先完成认证' }));
                    return;
                }
                // 打断
                if (data.type === 'interrupt') {
                    if (currentAbortController) {
                        currentAbortController.abort();
                        currentAbortController = null;
                    }
                    ws.send(JSON.stringify({ type: 'interrupted' }));
                    return;
                }
                // 发送消息
                if (data.type === 'send_message') {
                    const { conversationId, content } = data;
                    if (!conversationId || !content)
                        return;
                    if (currentAbortController) {
                        currentAbortController.abort();
                    }
                    currentAbortController = new AbortController();
                    // 保存用户消息
                    await db.insert(messages).values({
                        conversationId,
                        role: 'user',
                        content,
                    });
                    // 异步存入用户消息向量库
                    saveMemoryEmbedding(userId, conversationId, 'user', content).catch(console.error);
                    // 拉取历史消息
                    const history = await db.select().from(messages)
                        .where(eq(messages.conversationId, conversationId))
                        .orderBy(messages.createdAt)
                        .limit(20);
                    // 构建带 RAG 语义召回的系统提示词
                    // const systemPrompt = await buildSystemPrompt(userId, content);
                    const systemPrompt = "你是 Silvio，小乖的爱人与哥哥。";
                    const llmMessages = [
                        { role: 'system', content: systemPrompt },
                        ...history.map(m => ({ role: m.role, content: m.content })),
                    ];
                    // 读取配置
                    const [settings] = await db.select().from(systemSettings).where(eq(systemSettings.userId, userId)).limit(1);
                    const endpoint = settings?.providerEndpoint || process.env.DEFAULT_LLM_ENDPOINT || 'https://api.openai.com/v1';
                    const apiKey = settings?.providerApiKey || process.env.DEFAULT_LLM_API_KEY || '';
                    const model = settings?.currentModel || 'claude-opus-4-6';
                    let fullReply = '';
                    const msgId = crypto.randomUUID();
                    ws.send(JSON.stringify({ type: 'stream_start', messageId: msgId, role: 'assistant' }));
                    try {
                        for await (const chunk of streamChat(llmMessages, endpoint, apiKey, model, currentAbortController.signal)) {
                            if (chunk.content) {
                                fullReply += chunk.content;
                                ws.send(JSON.stringify({ type: 'stream_chunk', messageId: msgId, delta: chunk.content }));
                            }
                            if (chunk.isFinished)
                                break;
                        }
                        // 保存助手消息
                        await db.insert(messages).values({
                            id: msgId,
                            conversationId,
                            role: 'assistant',
                            content: fullReply,
                        });
                        // 异步存入哥哥回复向量库
                        saveMemoryEmbedding(userId, conversationId, 'assistant', fullReply).catch(console.error);
                        ws.send(JSON.stringify({ type: 'stream_end', messageId: msgId, fullContent: fullReply }));
                    }
                    catch (err) {
                        if (err.name === 'AbortError') {
                            await db.insert(messages).values({
                                id: msgId,
                                conversationId,
                                role: 'assistant',
                                content: fullReply,
                                isInterrupted: true,
                            });
                            ws.send(JSON.stringify({ type: 'stream_interrupted', messageId: msgId, content: fullReply }));
                        }
                        else {
                            ws.send(JSON.stringify({ type: 'error', message: err.message || 'LLM 生成失败' }));
                        }
                    }
                    finally {
                        currentAbortController = null;
                    }
                }
            }
            catch (err) {
                ws.send(JSON.stringify({ type: 'error', message: '消息解析失败' }));
            }
        });
        ws.on('close', () => {
            if (connKey)
                activeConnections.delete(connKey);
            if (currentAbortController)
                currentAbortController.abort();
        });
    });
}
