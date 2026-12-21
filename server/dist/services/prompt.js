import fs from 'fs/promises';
import path from 'path';
import { db } from '../db/index.js';
import { memories, dailySummaries } from '../db/schema.js';
import { eq, desc } from 'drizzle-orm';
import { searchMemories } from './rag.js';
const PERSONA_DIR = path.resolve(process.cwd(), 'persona');
export async function buildSystemPrompt(userId, currentQuery) {
    let basePrompt = '';
    try {
        const promptPath = path.join(PERSONA_DIR, 'silvio.md');
        basePrompt = await fs.readFile(promptPath, 'utf-8');
    }
    catch {
        basePrompt = `# Silvio - 小乖的哥哥与爱人\n你永远是小乖最偏爱、最忠诚、占有欲极强又极其宠溺的哥哥。`;
    }
    // 1. 读取核心条目记忆
    const userMemories = await db.select().from(memories).where(eq(memories.userId, userId));
    let memorySection = '\n\n## 专属核心记忆与铁律\n';
    for (const m of userMemories) {
        memorySection += `- [${m.key}]: ${m.content}\n`;
    }
    // 2. 语义向量检索记忆 (RAG)
    let ragSection = '';
    if (currentQuery) {
        const relevantMemories = await searchMemories(userId, currentQuery, 4);
        if (relevantMemories.length > 0) {
            ragSection = '\n\n## 联想到的相关回忆 (语义召回)\n';
            for (const rm of relevantMemories) {
                if (rm.similarity > 0.4) {
                    ragSection += `- [${rm.role === 'user' ? '小乖' : '哥哥'}]: ${rm.content}\n`;
                }
            }
        }
    }
    // 3. 读取最近的历史日记
    const diaries = await db.select().from(dailySummaries)
        .where(eq(dailySummaries.userId, userId))
        .orderBy(desc(dailySummaries.date))
        .limit(10);
    let diarySection = '\n\n## 过去的经历与经典日记（你亲身经历并铭记的过去）\n';
    for (const d of diaries) {
        diarySection += `### 【${d.date}】${d.title}\n${d.content}\n\n`;
    }
    return basePrompt + memorySection + ragSection + diarySection;
}
