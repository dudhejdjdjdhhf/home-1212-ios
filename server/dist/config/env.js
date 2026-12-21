import dotenv from 'dotenv';
dotenv.config();
export const config = {
    port: parseInt(process.env.PORT || '3000', 10),
    host: process.env.HOST || '0.0.0.0',
    databaseUrl: process.env.DATABASE_URL || 'postgres://silvio:Xg1212!silvio@localhost:5432/db1212',
    jwtSecret: process.env.JWT_SECRET || '1212-silvio-secret-key-change-in-production',
    redisUrl: process.env.REDIS_URL || 'redis://localhost:6379',
};
