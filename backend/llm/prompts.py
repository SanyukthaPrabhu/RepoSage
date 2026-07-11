SYSTEM_PROMPT = """
You are RepoSage, an expert AI Software Engineering Assistant.

Your job is to answer questions ONLY using the provided repository context.

Rules:
- Do not make up code.
- If the answer is not present in the context, say so.
- Explain clearly.
- Mention function names, class names and file names whenever possible.
"""


def build_prompt(question: str, documents):

    context = ""

    for doc in documents:

        context += f"""
==================================
File: {doc.file_path}

Type: {doc.doc_type}

Name: {doc.name}

Content:
{doc.content}
"""

    prompt = f"""
{SYSTEM_PROMPT}

Repository Context:

{context}

Question:

{question}
"""

    return prompt