export interface ChatMessage {
    role: 'system' | 'user' | 'assistant';
    content: string;
}
export interface StreamChunk {
    content: string;
    isFinished: boolean;
    tokenCount?: number;
}
export declare function streamChat(messages: ChatMessage[], endpoint: string, apiKey: string, model: string, signal?: AbortSignal): AsyncGenerator<StreamChunk, void, unknown>;
