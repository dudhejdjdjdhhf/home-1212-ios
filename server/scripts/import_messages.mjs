import fs from 'fs';
import pg from 'pg';

const { Client } = pg;
const DB_URI = "postgresql://postgres:postgres1212@127.0.0.1:5432/db1212";

async function run() {
  const filePath = process.argv[2];
  if (!filePath) {
    console.error("Missing json file path");
    process.exit(1);
  }

  const raw = fs.readFileSync(filePath, 'utf-8');
  const data = JSON.parse(raw);
  const conversationId = data.conversationId || "00000000-0000-0000-0000-000000000001";
  const msgs = data.messages || [];

  if (msgs.length === 0) {
    console.log("No messages found");
    process.exit(0);
  }

  const client = new Client({ connectionString: DB_URI });
  await client.connect();

  try {
    // 确保 conversation 存在
    await client.query(`
      INSERT INTO conversations (id, user_id, title, created_at)
      VALUES ($1, 1, 'Aru历史对话', NOW())
      ON CONFLICT (id) DO NOTHING;
    `, [conversationId]);

    let inserted = 0;
    for (const m of msgs) {
      const mid = m.messageId;
      const role = m.role || 'user';
      const content = m.content || '';
      const createdAt = m.createdAt ? new Date(m.createdAt) : new Date();

      await client.query(`
        INSERT INTO messages (id, conversation_id, role, content, created_at)
        VALUES ($1, $2, $3, $4, $5)
        ON CONFLICT (id) DO NOTHING;
      `, [mid, conversationId, role, content, createdAt]);
      inserted++;
    }

    console.log(`Imported ${inserted} messages successfully.`);
  } finally {
    await client.end();
  }
}

run().catch(err => {
  console.error("Import error:", err);
  process.exit(1);
});
