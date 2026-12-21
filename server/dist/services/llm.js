export async function* streamChat(messages, endpoint, apiKey, model, signal) {
    const url = `${endpoint.replace(/\/+$/, '')}/chat/completions`;
    const response = await fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${apiKey}`,
        },
        body: JSON.stringify({
            model,
            messages,
            stream: true,
            temperature: 0.7,
        }),
        signal,
    });
    if (!response.ok) {
        const errText = await response.text();
        throw new Error(`LLM 请求失败 [${response.status}]: ${errText}`);
    }
    const reader = response.body?.getReader();
    if (!reader)
        throw new Error('无法读取 LLM 响应流');
    const decoder = new TextDecoder('utf-8');
    let buffer = '';
    try {
        while (true) {
            const { done, value } = await reader.read();
            if (done)
                break;
            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            buffer = lines.pop() || '';
            for (const line of lines) {
                const trimmed = line.trim();
                if (!trimmed || trimmed.startsWith(':'))
                    continue;
                if (trimmed === 'data: [DONE]') {
                    yield { content: '', isFinished: true };
                    return;
                }
                if (trimmed.startsWith('data: ')) {
                    try {
                        const data = JSON.parse(trimmed.slice(6));
                        const delta = data.choices?.[0]?.delta?.content || '';
                        if (delta) {
                            yield { content: delta, isFinished: false };
                        }
                    }
                    catch (e) {
                        // 忽略非标准 chunk
                    }
                }
            }
        }
    }
    finally {
        reader.releaseLock();
    }
}
