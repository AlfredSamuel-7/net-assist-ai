import os
import glob
from typing import List, Dict, Any
import chromadb
from sentence_transformers import SentenceTransformer

class NetworkRAGEngine:
    def __init__(self, db_path: str = "chroma_db", collection_name: str = "network_knowledge"):
        """
        Initializes the RAG engine by setting up ChromaDB and loading the embedding model.
        """
        self.db_path = db_path
        self.collection_name = collection_name
        
        # Load local Sentence Transformer model
        print("Loading embedding model (all-MiniLM-L6-v2)...")
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        
        # Initialize persistent Chroma client
        print(f"Connecting to ChromaDB at: {db_path}")
        self.chroma_client = chromadb.PersistentClient(path=db_path)
        self.collection = self.chroma_client.get_or_create_collection(name=collection_name)

    def _chunk_markdown(self, content: str, filename: str) -> List[Dict[str, Any]]:
        """
        Splits markdown content into sections based on headings (#, ##, ###).
        Each section forms a coherent context chunk.
        """
        lines = content.split('\n')
        chunks = []
        current_header = "Introduction"
        current_chunk_lines = []

        for line in lines:
            stripped = line.strip()
            # If we hit a markdown header, we split the chunk
            if stripped.startswith('#'):
                # Save the current chunk if it has content
                if current_chunk_lines:
                    text = '\n'.join(current_chunk_lines).strip()
                    if text:
                        chunks.append({
                            "text": f"Source: {filename} > Section: {current_header}\n\n{text}",
                            "metadata": {"source": filename, "section": current_header}
                        })
                
                # Reset for the new section
                current_header = stripped.lstrip('#').strip()
                current_chunk_lines = [line]
            else:
                current_chunk_lines.append(line)

        # Append final chunk
        if current_chunk_lines:
            text = '\n'.join(current_chunk_lines).strip()
            if text:
                chunks.append({
                    "text": f"Source: {filename} > Section: {current_header}\n\n{text}",
                    "metadata": {"source": filename, "section": current_header}
                })

        return chunks

    def index_knowledge_base(self, knowledge_dir: str):
        """
        Reads all markdown files in the knowledge directory, chunks them,
        generates embeddings, and stores them in the ChromaDB collection.
        """
        if not os.path.exists(knowledge_dir):
            print(f"Knowledge directory '{knowledge_dir}' does not exist.")
            return

        # Find all markdown files
        md_files = glob.glob(os.path.join(knowledge_dir, "*.md"))
        if not md_files:
            print(f"No markdown files found in '{knowledge_dir}'.")
            return

        all_chunks = []
        for file_path in md_files:
            filename = os.path.basename(file_path)
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                chunks = self._chunk_markdown(content, filename)
                all_chunks.extend(chunks)
                print(f"Parsed {len(chunks)} chunks from {filename}")
            except Exception as e:
                print(f"Error reading {filename}: {e}")

        if not all_chunks:
            print("No text chunks found to index.")
            return

        # Prepare data for ChromaDB
        documents = [c["text"] for c in all_chunks]
        metadatas = [c["metadata"] for c in all_chunks]
        ids = [f"{c['metadata']['source']}_chunk_{i}" for i, c in enumerate(all_chunks)]

        # Generate embeddings in batch
        print(f"Generating embeddings for {len(documents)} chunks...")
        embeddings = self.model.encode(documents, show_progress_bar=True).tolist()

        # Add or update items in collection
        print("Upserting chunks to ChromaDB...")
        # To avoid duplicate IDs, we recreate or clear the collection if indexing fresh,
        # or we just upsert.
        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents
        )
        print(f"Successfully indexed {len(documents)} chunks in ChromaDB.")

    def get_collection_count(self) -> int:
        """
        Returns the number of documents in the collection.
        """
        return self.collection.count()

    def retrieve_relevant_context(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Embeds the query and retrieves the top_k most similar document chunks.
        """
        if self.collection.count() == 0:
            return []

        # Generate embedding for query
        query_embedding = self.model.encode([query]).tolist()[0]

        # Query vector database
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        retrieved_docs = []
        if results and "documents" in results and results["documents"]:
            # Flatten results if necessary (Chroma returns nested lists)
            docs = results["documents"][0]
            metadatas = results["metadatas"][0]
            distances = results["distances"][0] if "distances" in results else [0.0] * len(docs)
            ids = results["ids"][0]

            for i in range(len(docs)):
                retrieved_docs.append({
                    "id": ids[i],
                    "text": docs[i],
                    "metadata": metadatas[i],
                    "distance": distances[i]
                })

        return retrieved_docs

if __name__ == "__main__":
    # Quick standalone test
    engine = NetworkRAGEngine(db_path="chroma_db")
    engine.index_knowledge_base("knowledge")
    print(f"Total documents in DB: {engine.get_collection_count()}")
    
    # Try a simple query
    test_query = "How do I flush DNS cache on Windows?"
    results = engine.retrieve_relevant_context(test_query, top_k=2)
    print("\n--- Test Query Results ---")
    for r in results:
        print(f"Source: {r['metadata']['source']} (Distance: {r['distance']:.4f})")
        print(f"Content snippet:\n{r['text'][:200]}...\n")
