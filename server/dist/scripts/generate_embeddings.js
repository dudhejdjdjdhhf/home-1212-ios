import { db } from '../db/index.js';
import { messages } from '../db/schema.js';
import { saveMemoryEmbedding } from '../services/rag.js';
async function run() {
    console.log('开始同步历史消息向量...');
    const allMessages = await db.select({
        id: messages.id,
        conversationId: messages.conversationId,
        role: messages.role,
        content: messages.content
    }).from(messages).orderBy(messages.createdAt);
    console.log(`总共获取到 ${allMessages.length} 条历史消息`);
    let count = 0;
    for (const msg of allMessages) {
        if (!msg.content || msg.content.trim().length === 0)
            continue;
        try {
            await saveMemoryEmbedding(1, msg.conversationId, msg.role, msg.content);
            count++;
            if (count % 50 === 0) {
                console.log(`已完成向量化: ${count} / ${allMessages.length}`);
            }
        }
        catch (e) {
            console.error(`向量化失败 (msgId: ${msg.id}):`, e?.message || e);
        }
    }
    console.log(`全部完成！成功向量化 ${count} 条记忆。`);
    process.exit(0);
}
run();
