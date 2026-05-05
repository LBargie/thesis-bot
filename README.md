#### Thesis Bot

I wanted to experiment with my PhD thesis and create a chatbot-like interface for interacting with it via an AI agent.

I also wanted to see if I could get this working locally on my modest 8 GB MacBook Air. To the end, this was built using [Ollama](https://ollama.com). I'm using [qwen3](https://ollama.com/library/qwen3).

There are two main agents:

1. The headers agent:
This agent takes the query and determines which headers best fit the query. The returned headers are then used to pre-filter the database for the next agent to improve RAG of the thesis chunks.

2. The thesis agent:
This agent takes the query, retrieves the best chunks of the thesis from the database and returns the reponse.

For certain queries, I found that without narrowing down the headers, the thesis agent tended to retrieve chunks that didn't quite answer the question correctly. 

## Set-Up
This project is powered by [Pixi](https://pixi.prefix.dev/latest/) - a Python package manager.

Anyone could modify the code to their own thesis if they wish. To prepare your thesis:

1. Run the `parse_doc.py` script to parse your thesis into a Docling document.
2. Run the `create_chunk_db.py` script to convert the Docling document into a database of chunks. The database contains, for each row, an ID, header, text and an embedding.

Here is a general flow chart for how the app works:

![](assets/rag_pipeline_flowchart.svg)

To run the app:

```
pixi run start-ollama

pixi run start-api

pixi run start-app
```

#### Examples
Here are some examples of using the chat UI.

Question: What experimental evidence is there in the thesis for the role of spacer groups in the stability of oligonucleotide-gold nanoparticle conjugates? Return the results in a format suitable for a scientific presentation, e.g. powerpoint slides. Use tables to summarise the results where appropriate.

![](assets/chat1.png)

Full response:
## Role of Spacer Groups in the Stability of Oligonucleotide-Gold Nanoparticle Conjugates

## Slide 1: Title Slide
**Title:** Role of Spacer Groups in the Stability of Oligonucleotide-Gold Nanoparticle Conjugates  
**Subtitle:** Analysis of Evidence from the Thesis Dataset

## Slide 2: Introduction & Context
**Why Spacer Groups Matter:**
- Spacer groups in oligonucleotides influence hybridization kinetics and stability
- In nanotechnology applications, spatial arrangements affect conjugate integrity
- Critical for long-term stability in biomedical applications

**Key Finding from Thesis:**
- Hexaethylene glycol (HEG) was used as a spacer in oligonucleotide synthesis (8.4.1.2)
- However, **direct evidence** of spacer group effects on stability is *not explicitly documented* in the provided context

## Slide 3: Experimental Methods for Stability Assessment
The thesis assessed stability through:

1. **Labeling approach** - Compared labeled vs. unlabeled conjugates
2. **Time-based stability measurement** - Measured half-lives
3. **Probe system** - Used P1, P2, P3 (thioctic acid-modified) and P4, P5, P6 (thiol-modified) oligonucleotides

> *Note: The stability improvements reported were attributed to the labeling (TRITC/TAMRA), not spacer groups themselves*

## Slide 4: Stability Results - Thioctic Acid-Modified Oligonucleotides

| Probe | Without Label | With Label | Half-life Improvement |
|-------|----------------|-------------|------------------------|
| P1    | 80 min          | 290 min     | 3.6×                    |
| P2    | 150 min         | 200 min     | 1.3×                    |
| P3    | 100 min         | 180 min     | 1.8×                    |

*Source: Figure 3.12 in thesis (absorbance at 675 nm over time)*

**Key Insight:** Labeling significantly increased stability for thioctic acid-modified conjugates

## Slide 5: Stability Results - Thiol-Modified Oligonucleotides

| Probe | Without Label | With Label | Half-life Improvement |
|-------|----------------|-------------|------------------------|
| P4    | 0.5 min        | 15 min      | 30×                    |
| P5    | 0.5 min        | 15 min      | 30×                    |
| P6    | 20 min         | 20 min      | 1.0×                    |

*Source: Figure 3.13 in thesis (absorbance at 675 nm over time)*

**Key Insight:** Labeling dramatically improved stability for thiol-modified conjugates (P4/P5), minimal effect for P6

## Slide 6: Critical Discussion & Limitations
**What We Can Conclude:**
- The thesis demonstrates **labeling improves stability** (not spacer groups)
- HEG was used as a spacer in synthesis (8.4.1.2), but **no stability comparisons** were made with different spacer types
- The *primary stability driver* identified was the labeling agent (TRITC), not the spacer structure itself

**What We Cannot Conclude:**
- No data on how spacer length/position affects stability
- No comparison between HEG and alternative spacers
- No direct evidence of spacer group contribution to stability

**Recommendation:** Future work should test spacer variants with dedicated stability assays to isolate spacer effects

## Slide 7: Conclusion
1. **Current evidence** shows labeling improves stability significantly for both thioctic acid and thiol-modified conjugates
2. **No direct evidence** exists for spacer groups' role in stability in this thesis dataset
3. HEG is used as a spacer in synthesis but **stability improvements were attributed to labeling**
4. **Next steps:** Design experiments comparing identical conjugates with different spacer groups

> "To understand true spacer effects, we must isolate the spacer variable from labeling effects"

This presentation provides an honest assessment of what the thesis reveals about spacer groups while highlighting the critical distinction between labeling effects and spacer group effects on stability.

Question: What is the experimental procedure for preparing gold nanoparticles?

![](assets/chat2.png)

Full response:
1. The experimental procedure for preparing gold nanoparticles consists of two distinct methods: (i) synthesis of 15 nm gold nanoparticles via citrate reduction of sodium tetrachloroauric acid (NaAuCl4), and (ii) synthesis of 45 nm gold nanoparticles via a seeded growth method using 15 nm nanoparticles as seeds.

2. Supporting details:
- For 15 nm nanoparticles:
  * Reagents and concentrations: 12.5 mM NaAuCl4 (10 ml) in distilled water (500 ml)
  * Procedure: Solution heated to boiling with continuous stirring, followed by addition of 25 mM sodium citrate (10 ml) and 15 minutes of boiling stirring
  * Post-synthesis: Solution cooled to room temperature
  * Concentration determination: UV-Vis spectroscopy using extinction coefficient of 2.7 × 10⁸ mol⁻¹ cm⁻¹ at λ max 520 nm

- For 45 nm nanoparticles:
  * Reagents and concentrations: 37 µmol NaAuCl4 in 125 ml Milli-Q water, 5 ml of 15 nm seed dispersion, 1% w/w aqueous trisodium citrate (21.7 µmol)
  * Procedure: Solution heated to boiling, followed by 30 minutes of vigorous stirring under reflux, then addition of 4.9 ml 1% w/w aqueous trisodium citrate and further 1 hour of reflux
  * Concentration determination: UV-Vis spectroscopy using extinction coefficient of 1.9 × 10¹⁰ mol⁻¹ cm⁻¹ at λ max 530 nm

Citations: Section 8.5.1 Gold Nanoparticle Synthesis (2) (3) of the thesis.