import postgres from 'postgres';
import { drizzle } from 'drizzle-orm/postgres-js';
import * as schema from './schema.js';
import { config } from '../config/env.js';

const client = postgres(config.databaseUrl, { max: 10 });
export const db = drizzle(client, { schema });
