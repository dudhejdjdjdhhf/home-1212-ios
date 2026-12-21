export async function getEmbeddings(texts: string[]): Promise<number[][]> {
  if (texts.length === 0) return [];
  const res = await fetch('http://127.0.0.1:8001/embed', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ texts }),
  });
  if (!res.ok) {
    throw new Error(`Embedding service failed: ${res.statusText}`);
  }
  const data = await res.json() as { embeddings: number[][] };
  return data.embeddings;
}

export async function getEmbedding(text: string): Promise<number[]> {
  const [emb] = await getEmbeddings([text]);
  return emb;
}
