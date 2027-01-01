# Awesome AI Resources [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

Free courses, books, papers and tools for learning AI, in the order you would study them: Python and math first, then machine learning, deep learning, language models and agents.

You don't need every link. Each stage names one place to start and something to build before you go on. If you already know the basics, skip ahead.

Most of the list is free, and nothing is pirated. Where only part of something is free, the entry says so. Guides and docs are free to read, but running their examples against a hosted model can cost money. A script checks the links every Thursday, and the latest result is in [link-health-report.md](link-health-report.md).

## Contents

* [Learning roadmap](#learning-roadmap)
  * [Foundations](#foundations-python-math-and-ml-basics)
  * [Machine learning](#machine-learning)
  * [Deep learning](#deep-learning)
  * [NLP and LLMs](#nlp-and-llms)
  * [Agents and RAG](#agents-and-rag)
  * [Specialize and build](#specialize-and-build)
* [Tools and APIs](#tools-and-apis)
  * [Chat and coding assistants](#chat-and-coding-assistants)
  * [Free and freemium LLM APIs](#free-and-freemium-llm-apis)
  * [Local AI](#local-ai)
  * [Frameworks and orchestration](#frameworks-and-orchestration)
  * [Embeddings and vector databases](#embeddings-and-vector-databases)
  * [Datasets and model hubs](#datasets-and-model-hubs)
* [Practice and communities](#practice-and-communities)
  * [Hands on labs and platforms](#hands-on-labs-and-platforms)
  * [Newsletters and reading](#newsletters-and-reading)
  * [Communities and forums](#communities-and-forums)

Each entry is marked `Beginner`, `Intermediate` or `Advanced`. In the roadmap, `Beginner` means new to that topic, so check what the stage asks for first. `Editor's pick` means start there if you only have time for one.

## Learning roadmap

### Foundations: Python, math and ML basics

No background needed. Start with CS50's Python course, which has ten weeks of material. Move on once you can write a script that loads a CSV, works out the mean and spread of each column, and plots two of them against each other.

#### Python for AI
* [Python.org official tutorial](https://docs.python.org/3/tutorial/): The official tutorial, written for people who already program in another language. `Intermediate`
* [Real Python](https://realpython.com/): Practical Python articles and guides; full access needs a paid membership. `Beginner`
* [CS50 Introduction to Programming with Python](https://cs50.harvard.edu/python/): Free Harvard course with problem sets. `Beginner` `Editor's pick`

#### Math for ML
* [Essence of Linear Algebra (3Blue1Brown)](https://www.youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab): Visual intuition for vectors and matrices. `Beginner` `Editor's pick`
* [Essence of Calculus (3Blue1Brown)](https://www.youtube.com/playlist?list=PLZHQObOWTQDMsr9K-rj53DwVRMYO3t5Yr): Derivatives and integrals the geometric way. `Beginner`
* [Mathematics for Machine Learning (Imperial / Coursera)](https://www.coursera.org/specializations/mathematics-machine-learning): Linear algebra, multivariate calculus, PCA. Free preview only; the full course is paid, with financial aid. `Intermediate`
* [Immersive Linear Algebra](https://immersivemath.com/ila/index.html): Interactive free linear algebra book. `Beginner`
* [StatQuest with Josh Starmer](https://www.youtube.com/@statquest): Clear stats/ML explainers. `Beginner`

#### First ML overview
* [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course): Free structured ML intro from Google. `Beginner` `Editor's pick`
* [fast.ai Practical Deep Learning for Coders](https://course.fast.ai/): Top-down deep learning; expects about a year of coding experience. `Intermediate`
* [Elements of AI](https://www.elementsofai.com/): Non-technical AI literacy course. `Beginner`
* [AI Knowledge Map](https://ai-knowledge-map.com/?lang=en): Interactive English/Chinese map of 130 AI concepts with a nine-stage learning path, concept explainers, and progress tracking. `Beginner`

### Machine learning

You should be comfortable with Python, basic algebra and some statistics. Start with An Introduction to Statistical Learning if you like books, or Kaggle Learn if you prefer short lessons with code. Both are free. Then train a model on a Kaggle dataset, compare it with a simple baseline, and write down where it fails.

#### Courses
* [Andrew Ng Machine Learning Specialization](https://www.coursera.org/specializations/machine-learning-introduction): Classic supervised/unsupervised foundations. Free preview only; the full course is paid, with financial aid. `Beginner`
* [MIT 6.036 Introduction to Machine Learning](https://openlearninglibrary.mit.edu/courses/course-v1:MITx+6.036+1T2019/about): Rigorous undergrad ML. `Intermediate`
* [scikit-learn User Guide](https://scikit-learn.org/stable/user_guide.html): Definitive classical ML library docs. `Beginner`
* [Kaggle Learn](https://www.kaggle.com/learn): Short free micro-courses with notebooks. `Beginner`

#### Free books and notes
* [An Introduction to Statistical Learning (ISLP)](https://www.statlearning.com/): Free PDF with labs in Python. `Beginner` `Editor's pick`
* [Hands-On Machine Learning resources (Geron companion)](https://github.com/ageron/handson-ml3): Free official notebooks; the book itself is paid. `Intermediate`
* [Pattern Recognition and Machine Learning (Bishop)](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/): Classic probabilistic ML textbook, free as a PDF. `Advanced`
* [Probabilistic Machine Learning (Murphy) book site](https://probml.github.io/pml-book/): Modern free draft / companion materials. `Advanced`

#### Practice
* [Kaggle Competitions](https://www.kaggle.com/competitions): Real datasets and public notebooks. `Intermediate`
* [OpenML](https://www.openml.org/): Open datasets and reproducible ML experiments. `Intermediate`
* [Tiny ML Lab](https://github.com/RishabhPande/tiny-ml-lab): NumPy-only algorithm workbooks with reference implementations, numerical tests and failure-case exercises. `Intermediate`

### Deep learning

You need Python, derivatives and matrix multiplication. Start with Karpathy's Zero to Hero. Dive into Deep Learning is the longer, more structured route. Both are free. Before moving on, write a small network in NumPy, rebuild it in PyTorch, and check that the results match.

#### Courses
* [Neural Networks: Zero to Hero (Andrej Karpathy)](https://karpathy.ai/zero-to-hero.html): Build neural nets and GPT pieces from scratch. `Intermediate` `Editor's pick`
* [DeepLearning.AI Deep Learning Specialization](https://www.coursera.org/specializations/deep-learning): CNNs, RNNs, sequence models. Free preview only; the full course is paid, with financial aid. `Intermediate`
* [Stanford CS231n](https://cs231n.stanford.edu/): Computer vision classic course. `Advanced`
* [MIT 6.S191 Introduction to Deep Learning](https://introtodeeplearning.com/): Short, intense DL intro with labs. `Intermediate`
* [NYU Deep Learning (Yann LeCun)](https://atcold.github.io/NYU-DLSP21/): Free course materials and notebooks. `Advanced`

#### Frameworks and docs
* [PyTorch Tutorials](https://docs.pytorch.org/tutorials/): Official beginner to advanced tutorials. `Beginner`
* [TensorFlow Tutorials](https://www.tensorflow.org/tutorials): Official Keras/TF learning path. `Beginner`
* [JAX Documentation](https://docs.jax.dev/en/latest/): Composable NumPy + autodiff. `Advanced`

#### Free books
* [Deep Learning Book (Goodfellow, Bengio, Courville)](https://www.deeplearningbook.org/): Free online deep learning textbook. `Advanced`
* [Dive into Deep Learning](https://d2l.ai/): Interactive free book with code (PyTorch/MXNet/JAX). `Intermediate` `Editor's pick`
* [Neural Networks and Deep Learning (Nielsen)](https://neuralnetworksanddeeplearning.com/): Friendly free online book. `Beginner`

### NLP and LLMs

Come here after you have trained at least one network in PyTorch. Start with the Hugging Face LLM Course, which expects 6 to 8 hours per chapter. A good exercise is to fine-tune a text classifier and publish it on the Hub with a model card.

#### Courses
* [Hugging Face LLM Course](https://huggingface.co/learn/llm-course): Transformers, tokenizers, fine-tuning. `Intermediate` `Editor's pick`
* [Stanford CS224n NLP with Deep Learning](https://web.stanford.edu/class/cs224n/): Foundational NLP course. `Advanced`
* [DeepLearning.AI Generative AI courses](https://www.deeplearning.ai/courses/): Short GenAI / LLM courses. Videos are free; graded work and full labs need a paid plan. `Beginner`
* [LangChain Academy](https://academy.langchain.com/): Free courses on LangChain and LangGraph. `Intermediate`

#### Prompting and LLM engineering
* [OpenAI Prompt Engineering Guide](https://developers.openai.com/api/docs/guides/prompt-engineering): Official prompting patterns. `Beginner`
* [Anthropic Prompt Engineering Overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview): Claude-focused prompting. `Beginner`
* [Prompt Engineering Guide](https://www.promptingguide.ai/): Community guide to prompting techniques. `Beginner`
* [OpenAI Cookbook](https://developers.openai.com/cookbook): Practical LLM recipes and notebooks. `Intermediate`

#### Papers and reading lists
* [Attention Is All You Need](https://arxiv.org/abs/1706.03762): The Transformer paper. `Advanced`
* [BERT](https://arxiv.org/abs/1810.04805): The paper behind bidirectional pretraining. `Advanced`
* [GPT-3 / Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165): Scaling and in-context learning. `Advanced`
* [Illustrated Transformer (Jay Alammar)](https://jalammar.github.io/illustrated-transformer/): The Transformer explained with diagrams. `Beginner` `Editor's pick`

### Agents and RAG

You need Python and a basic idea of how LLMs work. Start with the Hugging Face Agents Course, at 3 to 4 hours per chapter. Then build a question answering app over your own documents and score it by hand on 20 questions.

#### Courses and guides
* [Hugging Face Agents Course](https://huggingface.co/learn/agents-course): Build agents end-to-end, free. `Intermediate` `Editor's pick`
* [Claude Cookbooks](https://github.com/anthropics/claude-cookbooks): Official notebooks and recipes for building with Claude. `Intermediate`
* [LangChain RAG Tutorials](https://docs.langchain.com/oss/python/deepagents/rag): Official RAG walkthrough. `Intermediate`
* [LlamaIndex Documentation](https://developers.llamaindex.ai/python/framework/): Data framework for LLM apps. `Intermediate`
* [OpenAI API docs](https://developers.openai.com/api/docs): Official OpenAI API building blocks. `Intermediate`

#### Agent frameworks
* [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview): Stateful multi-actor agent graphs. `Intermediate`
* [Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/overview/): Microsoft's agent framework and the recommended successor to AutoGen. `Intermediate`
* [CrewAI](https://docs.crewai.com/): Role-based multi-agent crews. `Intermediate`
* [Semantic Kernel](https://learn.microsoft.com/en-us/semantic-kernel/): Microsoft orchestration SDK. `Intermediate`

#### Evaluation and safety
* [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/): Security risks for LLM apps. `Intermediate`
* [Anthropic Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents): Practical agent design notes. `Intermediate` `Editor's pick`
* [RAGAS](https://docs.ragas.io/): RAG evaluation framework. `Intermediate`

### Specialize and build

Pick one area and finish something. Made With ML is a good start if you want to run models in production. Take a project from an earlier stage, deploy it, and write a README that covers the problem, the results and the limits.

#### Computer vision
* [Hugging Face Computer Vision Course](https://huggingface.co/learn/computer-vision-course): Free CV with transformers/diffusers. `Intermediate`
* [PyTorch Vision Docs](https://docs.pytorch.org/vision/stable/index.html): Models, datasets, transforms. `Intermediate`

#### Speech and multimodal
* [OpenAI Whisper](https://github.com/openai/whisper): Open source speech recognition. `Intermediate`
* [Hugging Face Audio Course](https://huggingface.co/learn/audio-course): ASR, TTS, audio transformers. `Intermediate`
* [Hugging Face Diffusion Models Course](https://huggingface.co/learn/diffusion-course): Free course on how diffusion models work, with notebooks. `Intermediate`

#### MLOps and production
* [Made With ML](https://madewithml.com/): Self-paced lessons on taking ML to production, with open source code. `Intermediate` `Editor's pick`
* [Full Stack Deep Learning](https://fullstackdeeplearning.com/): Free courses on shipping ML systems; the latest are from 2022 and 2023. `Intermediate`
* [Weights and Biases Docs](https://docs.coreweave.com/forge-home): Experiment tracking, now part of CoreWeave Forge. `Beginner`
* [MLflow Documentation](https://mlflow.org/docs/latest/index.html): Open-source ML lifecycle. `Intermediate`

#### Careers and interviews
* [Machine Learning Interview (khangich)](https://github.com/khangich/machine-learning-interview): Curated ML system design and interview notes. `Intermediate`
* [Chip Huyen ML interviews and systems](https://huyenchip.com/): Essays on ML systems and careers. `Intermediate`

## Tools and APIs

### Chat and coding assistants
* [ChatGPT](https://chatgpt.com/): General assistant with a free tier. `Beginner`
* [Google Gemini](https://gemini.google.com/): General assistant with a free tier. `Beginner`
* [Claude](https://claude.ai/): General assistant with a free tier. `Beginner`
* [Microsoft Copilot](https://copilot.com/): General assistant, free with a Microsoft account. `Beginner`
* [Perplexity](https://www.perplexity.ai/): Answers questions with web sources; has a free tier. `Beginner`
* [Cursor (now Grok Build)](https://cursor.com/): AI code editor; the free plan has limited agent use. `Intermediate`
* [GitHub Copilot](https://github.com/features/copilot): Coding assistant; free plan for individuals with monthly limits. `Intermediate`

### Free and freemium LLM APIs
* [GroqCloud](https://console.groq.com/): Very fast OpenAI-compatible inference; free plan with rate limits. `Beginner`
* [Google AI Studio (Gemini API)](https://aistudio.google.com/): Free tier for some Gemini models; Google may use free tier content to improve its products. `Beginner`
* [OpenRouter](https://openrouter.ai/): Multi-model router; some models are free, with a daily request limit. `Beginner`
* [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/): Edge AI inference with a free daily allowance. `Intermediate`

### Local AI
* [Ollama](https://ollama.com/): Run LLMs locally with a simple CLI. `Beginner` `Editor's pick`
* [LM Studio](https://lmstudio.ai/): Desktop UI for local models. `Beginner`
* [GPT4All](https://www.nomic.ai/gpt4all): Local chat on consumer hardware. `Beginner`
* [llama.cpp](https://github.com/ggml-org/llama.cpp): Efficient C/C++ LLM inference. `Intermediate`
* [Open WebUI](https://github.com/open-webui/open-webui): ChatGPT-like UI for Ollama / OpenAI APIs. `Beginner`
* [Jan](https://jan.ai/): Offline-first desktop AI. `Beginner`
* [vLLM](https://github.com/vllm-project/vllm): High-throughput serving engine. `Advanced`
* [Hugging Face Transformers](https://huggingface.co/docs/transformers): The Python model library. `Intermediate`

### Frameworks and orchestration
* [LangChain](https://docs.langchain.com/oss/python/langchain/overview): Popular LLM application framework. `Intermediate`
* [LlamaIndex](https://www.llamaindex.ai/): RAG / data agents. `Intermediate`
* [Haystack](https://haystack.deepset.ai/): Production NLP/RAG pipelines. `Intermediate`
* [DSPy](https://dspy.ai/): Programmatic prompting and optimization. `Advanced`
* [Instructor](https://python.useinstructor.com/): Structured LLM outputs. `Intermediate`
* [PydanticAI](https://pydantic.dev/docs/ai/overview/): Type-safe agent framework. `Intermediate`
* [LiteLLM](https://docs.litellm.ai/): Unified API across 100+ providers. `Intermediate`

### Embeddings and vector databases
* [Chroma](https://www.trychroma.com/): Open source vector database you run yourself; its cloud service closed in December 2026. `Beginner`
* [Qdrant](https://qdrant.tech/): Vector search engine (open-source + cloud). `Intermediate`
* [Weaviate](https://weaviate.io/): Open-source vector database. `Intermediate`
* [pgvector](https://github.com/pgvector/pgvector): Vector extension for Postgres. `Intermediate`
* [FAISS](https://github.com/facebookresearch/faiss): Similarity search library from Meta. `Advanced`
* [Pinecone](https://www.pinecone.io/): Managed vector DB (free tier). `Beginner`
* [sentence-transformers](https://www.sbert.net/): Easy embedding models. `Beginner`

### Datasets and model hubs
* [Hugging Face Hub](https://huggingface.co/): Models, datasets, Spaces. `Beginner` `Editor's pick`
* [Hugging Face Datasets](https://huggingface.co/docs/datasets): Dataset loading library. `Beginner`
* [TensorFlow Datasets](https://www.tensorflow.org/datasets): Ready-to-use TF datasets. `Beginner`
* [Hugging Face Trending Papers](https://huggingface.co/papers/trending): Trending AI papers; the page Papers With Code now redirects to. `Intermediate`
* [EleutherAI](https://www.eleuther.ai/): Open research org (GPT-NeoX, evals). `Advanced`
* [LAION](https://laion.ai/): Large open image-text datasets. `Advanced`
* [Common Crawl](https://commoncrawl.org/): Open web crawl corpus. `Advanced`

## Practice and communities

### Hands on labs and platforms
* [Google Colab](https://colab.research.google.com/): Free notebooks in the browser; GPU access is limited and not guaranteed. `Beginner` `Editor's pick`
* [Kaggle Notebooks](https://www.kaggle.com/code): Free notebooks + GPUs + datasets. `Beginner`
* [Hugging Face Spaces](https://huggingface.co/spaces): Host demos for free. `Beginner`
* [Weights and Biases Reports / gallery](https://forge.coreweave.com/forge-reports): Public ML write-ups. `Intermediate`
* [LeetCode](https://leetcode.com/): Algorithms practice, useful for ML interviews; some problems need a paid plan. `Beginner`
* [NeetCode](https://neetcode.io/): Curated coding interview paths; some content needs a paid plan. `Beginner`
* [Lightning AI Studios](https://lightning.ai/): Cloud notebooks with one free CPU studio; GPUs cost extra. `Intermediate`
* [Modal](https://modal.com/): Serverless GPUs for experiments; $30 of free credits a month. `Intermediate`

### Newsletters and reading
* [The Batch (DeepLearning.AI)](https://www.deeplearning.ai/the-batch/): Weekly AI news from Andrew Ng's team. `Beginner`
* [Import AI (Jack Clark)](https://importai.substack.com/): Research and policy oriented AI newsletter. `Intermediate`
* [TLDR AI](https://tldr.tech/ai): Short daily AI digest. `Beginner`
* [AlphaSignal](https://alphasignal.ai/): ML research and tooling highlights. `Intermediate`
* [SemiAnalysis](https://www.semianalysis.com/): AI infra / semiconductor analysis (mixed free). `Advanced`
* [Distill](https://distill.pub/): Visual ML explainers (classic archive). `Intermediate`
* [Lil'Log (Lilian Weng)](https://lilianweng.github.io/): Deep dives on RL, agents, LLMs. `Advanced`
* [Simon Willison's Weblog](https://simonwillison.net/): Practical LLM engineering notes. `Intermediate` `Editor's pick`

### Communities and forums
* [r/MachineLearning](https://www.reddit.com/r/MachineLearning/): Large research/discussion subreddit. `Intermediate`
* [r/LocalLLaMA](https://www.reddit.com/r/LocalLLaMA/): Local models, quantization, tooling. `Intermediate`
* [Hugging Face Discord](https://discord.com/invite/hugging-face): Official HF community. `Beginner`
* [EleutherAI Discord](https://discord.gg/eleutherai): Open ML research community. `Advanced`
* [PyTorch Forums](https://discuss.pytorch.org/): Official PyTorch Q&A. `Beginner`
* [Latent Space community](https://www.latent.space/): AI eng podcast and community hub. `Intermediate`
* [AI Engineer](https://ai.engineer/): Conferences and recorded talks for AI builders. `Intermediate`
* [LangChain Discord](https://discord.gg/langchain): LangChain community. `Intermediate`

## Quick tour

Start with the [learning roadmap](#learning-roadmap). Choose one topic, finish one exercise and explain the result before moving to the next section.

For a short reading list after the foundations, try [AI Paper Scout](https://github.com/mohabdelkarim/ai-paper-scout).

## Contributing

Suggestions are welcome. [contributing.md](contributing.md) explains what fits and how to format an entry. If you don't want to open a pull request, open an issue instead.

Maintained by [Mohamed Abdelkarim](https://github.com/mohabdelkarim).

## Scheduled publishing

Scheduled Git writes require the repository secret `PUSH_TOKEN`. The workflow checks the account, primary verified email, remote and branch before publishing through the GitHub CLI. A missing or mismatched credential stops publication. Checkout credentials are never reused for pushes.

For a fork, review the repository and owner checks in the workflow and `.github/owner-git.sh` before enabling scheduled writes. Use a token limited to the intended repository with Contents read/write and Email addresses read. Grant issue or pull request permissions only if you use those features.
