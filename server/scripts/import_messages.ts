import fs from 'fs';
import { db } from '../src/db/index.js';
import { messages, conversations } from '../src/db/schema.js';
import { sql } from 'drizzle-orm';

interface AruMessage {
  messageId: string;
  role: 'user' | 'assistant';
  content: string;
  createdAt: string;
  seq?: number;
}

interface DumpFile {
  conversationId?: string;
  messages: AruMessage[];
}

async function run() {
  const filePath = process.argv[2];
  if (!filePath) {
    console.error("用法: npx tsx scripts/import_messages.ts <json文件路径>");
    process.exit(1);
  }

  const raw = fs.readFileSync(filePath, 'utf-8');
  const data: DumpFile = JSON.parse(raw);
  const conversationId = data.conversationId || "00000000-0000-0000-0000-000000000001";
  const msgs = data.messages || [];

  if (msgs.length === 0) {
    console.log("没有要导入的消息");
    process.exit(0);
  }

  // 1. 确保会话存在
  await db.execute(sql`
    INSERT INTO conversations (id, user_id, title, created_at)
    VALUES (${conversationId}::uuid, 1, 'Aru历史对话', NOW())
    ON CONFLICT (id) DO NOTHING;
  `);

  let count = 0;
  for (const m of msgs) {
    const mid = m.messageId;
    const role = m.role || 'user';
    const content = m.content || '';
    const createdAt = m.createdAt ? new Date(m.createdAt) : new Date();

    await db.execute(sql`
      INSERT INTO messages (id, conversation_id, role, content, created_at)
      VALUES (
        ${mid}::uuid,
        ${conversationId}::uuid,
        ${role},
        ${content},
        ${createdAt}
      )
      ON CONFLICT (id) DO NOTHING;
    `);
    count++;
  }

  console.log(`成功导入 ${count} 条消息！`);
  process.exit(0);
}

run().catch(err => {
  console.error("导入出错:", err);
  process.exit(1);
});
