**Your Optimized Prompt:**  
"Act as an experienced Graph-RAG implementation specialist with a focus on practical, commercially viable solutions. I need a step-by-step guide to building a Graph-RAG Proof-of-Concept (PoC) that demonstrates how Graph-RAG improves standard RAG quality, using minimal data and simple code.  

Here’s my context:  
- I’m familiar with Python and standard RAG workflows (document loading → chunking → embedding → retrieval → generation).  
- I need the simplest implementation possible (avoid over-engineering) that’s foundationally suitable for commercial scaling.  
- Use a tiny dataset (e.g., 3-5 short documents) to validate the concept.  

Please structure your response to achieve these specific goals:  
1. **Core Concept Explanation**: Briefly explain *how* Graph-RAG addresses standard RAG limitations (e.g., missing entity relationships, fragmented context, hallucinations) and why this improves quality. Focus on 2-3 key mechanisms relevant to commercial use cases.  

2. **Tool Selection**: Recommend lightweight, commercially adaptable tools (e.g., LangChain for workflow, a minimal graph store like NetworkX or a SQLite-based graph library, and a basic embedding model). Justify why these choices balance simplicity and scalability.  

3. **Step-by-Step Implementation**:  
   - Provide code to load 3-5 sample documents (include sample text snippets I can copy-paste).  
   - Show how to extract entities/relationships and build a simple knowledge graph from them.  
   - Demonstrate integrating the graph with a standard RAG pipeline (include retrieval logic that combines vector similarity with graph traversal).  
   - Include generation code that uses both retrieved chunks and graph context to answer a query.  

4. **Quality Improvement Demo**:  
   - Design 2 test queries where standard RAG might fail (e.g., requires cross-document relationship understanding).  
   - Show side-by-side outputs: standard RAG vs. Graph-RAG.  
   - Explain *why* Graph-RAG performs better for each query (link to the specific graph elements that made the difference).  

5. **PoC to Commercialization Notes**: Highlight 2-3 minimal changes needed to scale this PoC (e.g., switching to a persistent graph database, optimizing entity extraction for domain-specific terms) that preserve the core quality improvements.  

All code must be runnable with minimal dependencies, include clear comments, and prioritize readability over brevity. Focus on actionable takeaways that directly teach me *how* Graph-RAG enhances quality, not just what it is."  


**Key Improvements:**  
Key Improvements:
・Directly Addresses Quality Enhancement: Mandates explicit comparisons (standard RAG vs. Graph-RAG) and causal analysis (identifying impactful graph elements) to meet the core need for quality improvement.
・Balances Simplicity & Commercial Viability: Specifies lightweight tooling and incorporates scalability considerations, ensuring practical implementation without over-engineering while maintaining commercial feasibility.
・Optimized for PoC Validation: Requires only minimal datasets and employs targeted test queries designed to isolate and demonstrate Graph-RAG's unique value proposition.
・Action-Oriented Learning Path: Structures the process into concrete, executable steps (from coding to analysis), focusing on practical application over theoretical discussion, aligning with hands-on objectives.


**Techniques Applied:**  
Role assignment (specialist with commercial focus), constraint-based guidance (tool selection, dataset size), chain-of-thought structure (step-by-step workflow), and contrastive learning (side-by-side RAG comparisons).  


**Pro Tip:** When using this prompt, after receiving the response, focus first on running the side-by-side query tests. The concrete quality differences will make the Graph-RAG mechanisms (like relationship traversal) far easier to understand than theoretical explanations alone.