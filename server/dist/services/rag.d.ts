export interface RetrievedMemory {
    id: string;
    role: string;
    content: string;
    similarity: number;
}
export declare function searchMemories(userId: number, query: string, limit?: number): Promise<RetrievedMemory[]>;
export declare function saveMemoryEmbedding(userId: number, conversationId: string, role: string, content: string): Promise<void>;
