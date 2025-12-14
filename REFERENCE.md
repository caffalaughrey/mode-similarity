# Modal Affinity Reference

## Data model 
Represent a mode as:
* `pcset`: set of pitch classes `{0..11}` relative to tonic (or absolute if you prefer)
* `scale`: ordered list of pcs in ascending order within octave (for step pattern)
* `step_pattern`: list of adjacent intervals in semitones that sums to 12 (for “shape”)
* `ic_vector`: interval-class vector length 6
* `triads`: list of chord objects derivable from scale degrees
* `sevenths`: list of seventh-chord objects derivable from scale degrees
* `symmetry_order`: number of non-trivial transpositions that map the set to itself
* `functional_profile`: dict mapping degree (or pc) → weights

Your scoring function becomes a weighted sum across categories.

---

## 1) Pitch overlap similarity

### What it means to a composer

“How many notes stay the same if I change mode?”
High overlap = **smooth colour shift** (common-tone glue).
Low overlap = **scene change** (new world).

### What to compute

Treat each mode as a pitch-class set relative to tonic.

Common metrics:

* **Intersection count**: `|A ∩ B|`
* **Jaccard similarity**: `|A ∩ B| / |A ∪ B|`
* **Asymmetric containment** (useful): `|A ∩ B| / |A|`
  (“How much of my current world survives?”)

### Failure modes

* High overlap can still feel like a *big* change if the altered tones are **structurally central** (e.g., leading tone).
* Low overlap can still sound smooth if voice-leading is strong.

### Composer-oriented tweak

Weight specific pcs more heavily (e.g., tonic, dominant, leading tone, characteristic degree).
That becomes a bridge to “functional_profile”, but you can keep overlap as “raw similarity”.

---

## 2) Interval-vector similarity

### What it means to a composer

“Does the *geometry* of this scale feel similar?”
This is the “fingerprint” of:

* melodic contour habits
* available leaps
* consonance/dissonance distribution
* characteristic tension colours

Two scales can share few notes but still feel related if their interval makeup is close.

### What to compute

There are two usable “shape” layers:

#### (A) Step-pattern similarity (local adjacency)

Example: major = `[2,2,1,2,2,2,1]`

Compute:

* exact match or edit distance
* cyclic rotation allowance (optional if mode is rotation of parent)
* histogram similarity of steps (counts of 1s/2s/3s…)

This is very composer-intuitive.

#### (B) Interval-class vector similarity (global interval inventory)

IC vector counts occurrences of interval classes 1..6 among all pairs in the set.

Compute:

* cosine similarity
* Euclidean distance (then invert to similarity)

### Failure modes

* IC vectors can treat very different step patterns as similar.
* Step-pattern alone misses “global symmetry” effects.

### Composer-oriented tweak

Use both: step-pattern gets more weight for melodic writing; IC vector gets more weight for harmonic colour.

---

## 3) Tertian-harmony similarity

### What it means to a composer

“What kinds of *stacked-third* sonorities does this mode naturally supply?”
This correlates with:

* how ‘tonal’ it feels
* what kinds of cadences are likely
* whether the harmony sounds triadic vs. synthetic

### What to compute

From each mode, generate tertian chords by stacking diatonic thirds **within the mode** (not within major/minor).

At minimum compute:

* all triads (3 notes) on each degree
* all seventh chords (4 notes) on each degree
  Optionally:
* ninths (5 notes) for jazz-like behaviour

Classify each chord:

* triad quality: maj/min/dim/aug/sus (if you include)
* seventh type: Maj7, dom7, min7, half-dim, dim7
* “dominant-capable”: contains tritone + supports resolution target (see cadential section)

Then define similarity between two modes as similarity of these chord inventories. Options:

* multiset Jaccard over chord qualities
* weighted counts (e.g., major triads weight 2, diminished 1, augmented 1.5)
* degree-aware comparison (I-like chords vs V-like chords), if you have a notion of tonic

### Failure modes

* Octatonic/whole-tone generate lots of “dominant-like” chords but with **no hierarchy**; inventory alone can overestimate tonal affinity.
* Enharmonic ambiguity makes root-based naming unstable; you should compare by pitch-class content + quality, not by spelled root names.

### Composer-oriented tweak

Let the user choose “harmonic idiom weights”:

* “triadic composer mode”: heavy weight on major/minor triads
* “jazz mode”: heavy weight on dom7/altered
* “modernist mode”: weight on symmetrical sets

---

## 4) Cadential-strength similarity

### What it means to a composer

“How easily can this mode create *directed motion* toward a centre?”
This is less about consonance, more about **polarity**.

Cadential strength rises with:

* leading-tone presence
* semitone approaches to tonic or dominant
* tritone resolution affordance

### What to compute (deterministically)

Pick a tonic pc (0 in relative representation).

Compute a **cadence potential score** for a mode:

Core components:

1. **Leading-tone indicator**: is `pc=11` present relative to tonic?
   (i.e., scale contains major seventh)
2. **Semitone-to-tonic count**: how many pcs are 1 semitone away from tonic (pc=1 or 11)
3. **Dominant triad presence**: do we have {7,11,2} relative (V major triad) or at least {7,2}?
4. **Tritone availability**: does set contain any interval class 6 pairs? (or count them)
5. **Dominant seventh availability**: can we form a chord containing {7,11,2,5} relative (V7) or a tritone-bearing 4-note chord?

Then for similarity between two modes:

* compare their cadence scores (distance)
* optionally compare “cadence vector” components rather than a single number

### Failure modes

* Some styles cadence without leading tones (modal cadences, plagal emphasis, drones).
* Pentatonic “cadences” are often registral/formal rather than functional.

### Composer-oriented tweak

Offer multiple cadential models:

* **Common-practice** (LT + V–I)
* **Modal** (finalis + reciting tone + stepwise closure)
* **Drone-centric** (tonic stability via sustained pedal; cadence from density reduction)

Even if you implement only one initially, design the API so you can swap.

---

## 5) Symmetry-difference similarity

### What it means to a composer

“How much does this mode resist hierarchy / tonic identity?”
High symmetry tends to feel:

* floating
* intensified
* “machine-like” or “ritual”
* modulatory / ambiguous

Low symmetry tends to feel:

* centred
* directional
* rhetorically cadential

### What to compute

For a pcset S, compute **transpositional symmetry order**:

`order = count of k in 1..11 such that transpose(S, k) == S`

Examples:

* major scale: order 0 (no non-trivial symmetries)
* whole tone: order 5 (k=2,4,6,8,10)
* octatonic: order 2 (k=3,6,9) → actually 3 non-trivial, count carefully
* diminished seventh chord: order 3 (k=3,6,9)

Similarity:

* `symmetry_similarity = 1 - normalized_abs(orderA - orderB)`
  or treat symmetry as a penalty if you want “tonal closeness”.

### Failure modes

* Symmetry doesn’t automatically mean “unstable” if you impose a pedal, rhythm, register, or orchestration hierarchy.
* But as a *collection property*, it’s a good predictor.

### Composer-oriented tweak

Expose symmetry as a control knob:

* “increase symmetry to blur function”
* “decrease symmetry to reassert rhetoric”

---

## 6) Functional-profile similarity

### What it means to a composer

“Even if two modes share notes, do they *behave* similarly?”
This captures the difference between:

* a scale as a set
* a mode as a *grammar*

Functional profile is where you encode:

* stable degrees (rest points)
* tendency degrees (leaning tones)
* degrees that support tonic/dominant sonorities
* characteristic colour degrees (Lydian #4, Dorian 6, Phrygian b2, etc.)

### What to compute

This is the one category that is partly “designed” rather than purely derived.

Represent each mode as a vector over degrees (or pcs) of features, e.g.:

For each pc in the mode, store weights like:

* `stability_weight` (0..1)
* `tendency_to_tonic` (0..1)
* `dominant_support` (0..1)
* `characteristicness` (0..1)

Then collapse to a single vector and compare via cosine similarity.

#### How to assign weights deterministically

You can derive a lot of it from basic rules:

* Stability tends to correlate with:

  * membership in tonic triad (0,4,7)
  * consonant intervals to tonic (IC 0/3/4/5/7… you’ll implement via pc distances)
  * absence of semitone adjacency to tonic (tendency tones)

* Tendency correlates with:

  * semitone distance to tonic or dominant
  * being the third of a dominant-capable chord
  * being part of tritone pairs

* Characteristicness can be hard-coded per known mode:

  * Lydian: #4 gets high characteristicness
  * Dorian: 6
  * Mixolydian: b7
  * Phrygian: b2
  * Acoustic: #4 and b7 (depending on definition)

You can start with a table for common modes, then gradually replace with derivations.

### Failure modes

* Functional behaviour is style-dependent.
* A composer may intentionally override it (pedals, quartal harmony, planing).

### Composer-oriented tweak

Keep it editable:

* let the composer override weights
* store profiles as JSON presets

This makes your tool genuinely useful, because it becomes *your* language.

---

# How these categories map to musical intention

This is the composer-facing “which knob does what” summary you asked for:

* **Pitch overlap** → smoothness of palette shift (common-tone continuity)
* **Step pattern / interval vector** → melodic feel, contour habits, “gestural similarity”
* **Tertian harmony** → how triadic/functional your harmony can remain
* **Cadential strength** → how strongly the system pulls toward a centre
* **Symmetry difference** → blur vs hierarchy, stability vs ambiguity at the collection level
* **Functional profile** → rhetorical behaviour: where phrases want to rest, lean, and resolve

A useful UI (even CLI output) is to print these as separate scores so you can *choose* the kind of affinity you want.
