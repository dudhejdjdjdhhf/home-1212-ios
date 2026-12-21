import { db } from '../db/index.js';
import { sql } from 'drizzle-orm';
import { getEmbedding } from './embedding.js';

export interface RetrievedMemory {
  id: string;
  role: string;
  content: string;
  similarity: number;
}

export async function searchMemories(userId: number, query: string, limit = 5): Promise<RetrievedMemory[]> {
  try {
    const queryEmb = await getEmbedding(query);
    const vectorStr = `[${queryEmb.join(',')}]`;

    const results = await db.execute(sql`
      SELECT id, role, content, 1 - (embedding <=> ${vectorStr}::vector) as similarity
      FROM conversation_memories
      WHERE user_id = ${userId} AND embedding IS NOT NULL
      ORDER BY embedding <=> ${vectorStr}::vector
      LIMIT ${limit};
    `);

    const rows: any[] = Array.isArray(results) ? results : ((results as any).rows ?? []);
    return rows.map(row => ({
      id: row.id,
      role: row.role,
      content: row.content,
      similarity: parseFloat(row.similarity),
    }));
  } catch (err) {
    console.error('RAG 检索失败:', err);
    return [];
  }
}

export async function saveMemoryEmbedding(userId: number, conversationId: string, role: string, content: string) {
  try {
    const emb = await getEmbedding(content);
    const vectorStr = `[${emb.join(',')}]`;

    await db.execute(sql`
      INSERT INTO conversation_memories (user_id, conversation_id, role, content, embedding)
      VALUES (${userId}, ${conversationId}::uuid, ${role}, ${content}, ${vectorStr}::vector);
    `);
  } catch (err) {
    console.error('保存向量记忆失败:', err);
  }
}
