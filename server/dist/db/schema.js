import { pgTable, serial, text, timestamp, boolean, jsonb, integer, uuid } from 'drizzle-orm/pg-core';
export const users = pgTable('users', {
    id: serial('id').primaryKey(),
    username: text('username').notNull().unique(),
    passwordHash: text('password_hash').notNull(),
    nickname: text('nickname').notNull().default('小乖'),
    avatar: text('avatar'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
export const conversations = pgTable('conversations', {
    id: uuid('id').defaultRandom().primaryKey(),
    userId: integer('user_id').references(() => users.id).notNull(),
    title: text('title').notNull().default('新的温存'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
    updatedAt: timestamp('updated_at').defaultNow().notNull(),
});
export const messages = pgTable('messages', {
    id: uuid('id').defaultRandom().primaryKey(),
    conversationId: uuid('conversation_id').references(() => conversations.id).notNull(),
    role: text('role').notNull(), // 'user' | 'assistant' | 'system'
    content: text('content').notNull(),
    tokenCount: integer('token_count').default(0),
    cost: text('cost').default('0'),
    isInterrupted: boolean('is_interrupted').default(false),
    metadata: jsonb('metadata'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
export const memories = pgTable('memories', {
    id: serial('id').primaryKey(),
    userId: integer('user_id').references(() => users.id).notNull(),
    key: text('key').notNull(),
    content: text('content').notNull(),
    category: text('category').default('fact'), // fact, preference, rule, emotion
    importance: integer('importance').default(1),
    createdAt: timestamp('created_at').defaultNow().notNull(),
    updatedAt: timestamp('updated_at').defaultNow().notNull(),
});
export const dailySummaries = pgTable('daily_summaries', {
    id: serial('id').primaryKey(),
    userId: integer('user_id').references(() => users.id).notNull(),
    date: text('date').notNull(), // YYYY-MM-DD
    title: text('title').notNull(),
    content: text('content').notNull(),
    rawConversationIds: jsonb('raw_conversation_ids'),
    createdAt: timestamp('created_at').defaultNow().notNull(),
});
export const systemSettings = pgTable('system_settings', {
    id: serial('id').primaryKey(),
    userId: integer('user_id').references(() => users.id).notNull(),
    currentModel: text('current_model').notNull().default('claude-opus-4-6'),
    providerEndpoint: text('provider_endpoint').notNull().default(''),
    providerApiKey: text('provider_api_key').notNull().default(''),
    temperature: text('temperature').default('0.7'),
    maxTokens: integer('max_tokens').default(4096),
    updatedAt: timestamp('updated_at').defaultNow().notNull(),
});
