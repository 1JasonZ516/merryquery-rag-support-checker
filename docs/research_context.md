# Research Context

## MerryQuery

MerryQuery is an educational AI system developed by researchers at North Carolina State University. Its published design combines retrieval-augmented generation with course-grounded responses, citations, instructor controls, and learning-support features. This portfolio is a separate GEARS project built around that research system; it is not an official MerryQuery release.

The original MerryQuery paper lists Benyamin Tabarsi, Aditya Basarkar, Xukun Liu, Dongkuan (DK) Xu, and Tiffany Barnes as authors. The public research references are listed in the main [README](../README.md#merryquery).

## Why retrieved-evidence quality matters

In a RAG assistant, retrieval narrows a document collection to a set of chunks that are supplied as context for generation. A retrieved chunk can be topically related without containing the exact value, boundary condition, exception, or source agreement needed to answer the query. A citation therefore does not by itself establish evidence sufficiency.

Educational settings make this distinction consequential. Instructors may need to decide whether an answer is grounded in complete course evidence, whether outdated and current policies conflict, or whether an ambiguous question invites an unsupported assumption. These are evidence-audit questions rather than claims about the intrinsic correctness of a language model.

## Project position

The GEARS project added a bounded audit layer after retrieval:

1. take the student query and the final ordered retrieved chunks;
2. assess requirement coverage as Support;
3. compare like-for-like claims as Consistency;
4. emit a short rationale and a cautious warning when required;
5. preserve the result in an instructor-facing Query Trace.

The project combined a deterministic offline baseline with local integration work. The controlled evaluation used synthetic data only. No real student interaction, course-private content, or student outcome was evaluated for this portfolio.
