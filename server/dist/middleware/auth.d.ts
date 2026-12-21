import { FastifyRequest, FastifyReply } from 'fastify';
import { TokenPayload } from '../utils/jwt.js';
declare module 'fastify' {
    interface FastifyRequest {
        user?: TokenPayload;
    }
}
export declare function authenticate(request: FastifyRequest, reply: FastifyReply): Promise<undefined>;
