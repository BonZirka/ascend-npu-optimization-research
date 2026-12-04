# AgentPRO

AgentPRO asks what additional optimization becomes justified after generated code and fresh observations are available. Its playlist example makes the distinction between changing model-generation boundaries and removing tool work particularly concrete.

## 1. Establish the data already in hand

Suppose the current authorized library snapshot contains a playlist record with `song_ids = [17, 23, 41]`. These IDs are illustrative. A later piece of generated code wants the membership IDs, but proposes fetching a full playlist response again.

```python
# Before: fetch full data to extract only IDs.
response = read_playlist(p)
ids.update(song["id"] for song in response["songs"])

# After: supply the supported membership-ID view.
response = membership_id_view(p)
ids.update(song["id"] for song in response["songs"])
```

Both consumers produce `{17, 23, 41}` under the stated conditions. The view is not a replacement for every field in a full playlist response.

## 2. Locate the exact operation in the authors' figure

![Original AgentPRO generation-region and playlist example](../assets/agentpro-figure2.png)

*Original Figure 2, PDF p.4. Read the region changes and the operation rewrite separately.*

The example's operation rewrite removes four planned playlist reads while preserving ID processing and 79 song-detail reads. A fresh model call remains. It does not establish a model-call or generated-token saving from this read replacement alone. [§4.4](https://arxiv.org/html/2611.00628v1)

The top of the figure groups compatible generation duties into regions. That can change model-generation boundaries. The lower read substitution changes dispatched tool work. The two transformations affect different costs even when they coexist in one execution.

## 3. Check what makes the substitution valid

| Current fact / consumer | Decision |
| --- | --- |
| Consumer only needs membership IDs; snapshot and authorization remain applicable | The restricted view can satisfy the supported consumer |
| Consumer later needs `playlist.name` | Keep/fall back to a read supplying that field |
| Membership changed since the observation | Revalidate or fetch current data |
| Consumer depends on unsupported order, aliasing or mutations | The restricted rewrite is not justified by this example |

The opportunity becomes visible between generation and dispatch: the system can inspect the concrete operation and current observation. A prior high-level plan alone may not expose that exact redundant read.

## 4. Carry evidence into later executions carefully

![Original AgentPRO shared infrastructure and proposed extensions](../assets/agentpro-figure4.png)

*Original Figure 4, PDF p.6. The bottom box explicitly identifies proposed extensions.*

JIT decisions use initial plans/contracts; adaptive checks use current generated code and observations; PGO reuses prior evidence after checking current applicability. An old successful rewrite is a candidate rule whose conditions must still hold.

The prototype implements bounded guarded mechanisms. Its implementation-status table states that the general safe-point adaptive recompilation design is not implemented. Read the architecture as implemented parts plus explicit proposed extensions, rather than a complete general effect-aware compiler. [§4.7 and Table 3](https://arxiv.org/abs/2611.00628v1)

## 5. Name the result precisely

For this example the result is an eligible operation replacement and evidence explaining why a particular tool read can be avoided. Model generation, tool dispatch and downstream work remain separately accountable. This is the useful pattern to discuss before comparing aggregate token or latency results.

Further reading: [existing review](../../../papers/AgentPRO.md), [original paper](https://arxiv.org/abs/2611.00628v1).
