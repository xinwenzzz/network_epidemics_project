# Theory and exact model specification

## 1. Contact networks

Let G=(V,E) be a static, simple, undirected graph with N nodes, M edges, adjacency
matrix A, and degree k_i=sum_j A_ij. An edge represents one possible infectious
contact, with the same transmission rate in either direction. The measured mean
degree is `<k>=2M/N`. Degree variance is `<k^2>-<k>^2`.

The local clustering coefficient is C_i=2t_i/[k_i(k_i-1)] when k_i>=2, where t_i
counts triangles incident to node i; use C_i=0 otherwise. Mean local clustering
averages C_i over all nodes. Transitivity is three times the number of triangles
divided by the number of connected triples. These are different statistics.

The review by [Pastor-Satorras et al. (2015)](https://doi.org/10.1103/RevModPhys.87.925)
motivates considering heterogeneous contacts and distinguishing degree-based
approximations from models that retain local network structure. Here, all graph
properties used in interpretation are measured from the generated graphs.

## 2. Five exactly edge-matched graph ensembles

For even k, every graph has M=Nk/2 edges:

- **Random regular:** NetworkX `random_regular_graph(k,N)` fixes every degree to k.
- **Erdos-Renyi G(N,M):** `gnm_random_graph` samples a simple graph with a fixed
  number of edges. This fixes mean degree exactly, unlike G(N,p), which fixes it
  only in expectation.
- **Preferential attachment:** start from a complete graph on k+1 nodes and
  attach each new node to m=k/2 existing nodes with preferential attachment.
  The initial clique has m(k+1) edges, so the final graph has
  m(k+1)+m[N-(k+1)]=mN edges. This is a specified seed variation of the BA
  construction, not the default NetworkX seed and not a fitted power law.
- **Clustered WS:** start from a k-neighbor ring and rewire edges with probability
  p=0.05 using `watts_strogatz_graph`. N and M are preserved, but individual
  degrees need not remain k.
- **Degree-preserving rewired:** copy the WS graph, then use successful simple
  double-edge swaps. A swap replaces (u,v),(x,y) with (u,x),(v,y), rejecting loops
  and existing edges. Every node degree and the edge count remain fixed.

No family is rejected or repaired for disconnectedness. Uniform seeding includes
isolates and small components. Path lengths are measured on the largest connected
component, and its size is reported separately. A fixed swap count is a practical
randomization procedure, not a proof of uniform sampling or Markov-chain mixing.

See the primary [NetworkX graph-generator documentation](https://networkx.org/documentation/stable/reference/generators.html)
and [double-edge-swap documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.swap.double_edge_swap.html).

## 3. Continuous-time Markov SIR

Node i has state X_i in {S,I,R}. A susceptible node with q infectious neighbors
becomes infected at rate beta*q. Each infectious node recovers independently at
rate gamma. Recovered nodes remain immune. There are no births, deaths,
reinfections, external introductions, or changes to the graph.

The transitions are

    S_i -> I_i at rate beta * sum_j A_ij * 1[X_j=I]
    I_i -> R_i at rate gamma.

beta is a rate **per SI edge**, not a probability per step and not a total
contact budget per person. Therefore, high-degree infectious nodes can generate
more total infection hazard. gamma has units inverse model time; 1/gamma is the
mean infectious period. All numerical units are arbitrary.

Define E_SI as the number of edges with one susceptible and one infectious
endpoint. The total rate is a=beta*E_SI+gamma*I. The direct stochastic simulation
algorithm used in `sir.py` performs these steps:

1. Draw a waiting time Delta_t from Exp(a).
2. Choose an infection with probability beta*E_SI/a; otherwise choose recovery.
3. For infection, choose uniformly from the SI edges and infect its S endpoint.
   Multiple infected neighbors therefore give the correct summed hazard.
4. For recovery, choose uniformly from infectious nodes.
5. Update only affected SI edges, record counts if requested, and repeat.

This is an implementation of the Gillespie direct method; it does not approximate
time with a fixed step. Every node can experience at most one infection and one
recovery. With gamma>0, finite graphs reach extinction almost surely. For one
initial case and Z total infected nodes, the number of events is exactly 2Z-1.

## 4. Marginal edge transmissibility

Let infection of a particular susceptible neighbor occur after X~Exp(beta), and
let the source recover after Y~Exp(gamma). For independent competing clocks,

    T = P(X < Y)
      = integral_0^infinity beta*exp[-(beta+gamma)t] dt
      = beta/(beta+gamma).

This is a marginal probability for one edge. It is not beta/gamma, and it is
not 1-exp(-beta/gamma), which would correspond to a fixed infectious duration
of 1/gamma. All transmissions from one source share that source's recovery time,
so their outcomes are not generally independent after averaging over recovery.

[Kenah and Robins (2007)](https://doi.org/10.1103/PhysRevE.76.036113) explain why
independent bond percolation does not in general reproduce the full stochastic
SIR outbreak-size distribution or outbreak probability with random infectious
periods. The project therefore simulates the actual Markov process and uses
transmissibility only for an explicit analytical benchmark.

## 5. Excess degree and a branching benchmark

In a large, locally tree-like, uncorrelated network, following a random edge
reaches degree k with probability `kP(k)/<k>`. One edge has already been used to
arrive, so the expected number of remaining contacts is

    k_excess = sum_k (k-1)*kP(k)/<k>
             = (<k^2>-<k>)/<k>.

Multiplying by marginal transmissibility gives the early branching benchmark

    R_branch = T * k_excess.

Its crossing R_branch=1 gives

    T_c = 1/k_excess,
    beta_c = gamma/(k_excess-1), provided k_excess>1.

If k_excess<=1 there is no finite positive crossing. For a k=6 regular graph,
k_excess=5, T_c=0.2, and beta_c=0.05 at gamma=0.2. This is an asymptotic
tree-like benchmark, not an exact critical value for each finite graph. A small
outbreak can occur below it and an early extinction can occur above it.

At fixed `<k>`, increasing degree variance increases this benchmark's k_excess.
That algebra does not imply a universal ordering of finite-network final sizes.
Clustering, degree correlations, index-case selection, finite size, and component
structure can invalidate or modify the underlying branching approximation.
In particular, the formula predicts the same value for a WS graph and its
degree-preserving copy even when their simulated outcomes differ.

The generating-function perspective is described in
[Newman (2002)](https://arxiv.org/abs/cond-mat/0201433); the random-recovery caveat
above must be retained when relating it to the present model.

## 6. Homogeneous SIR reference

For fractions s+i+r=1, define `b=beta*<k>` and consider

    ds/dt = -b*s*i,
    di/dt =  b*s*i - gamma*i,
    dr/dt =  gamma*i.

`well_mixed_sir` integrates these equations with fourth-order Runge-Kutta,
substeps at most 0.01 model time, and a smaller rate-dependent step when needed.
The ODE is a pedagogical reference. It does not include stochastic extinction,
neighbor correlations, or persistent depletion of local susceptible contacts.
Its early-growth ratio b/gamma is different from the network branching benchmark.
Neither one should be substituted into the other without stating assumptions.

## 7. Observables and uncertainty

Let Z=R(infinity) and let I(t) include the initial case at t=0:

- Final infected fraction: Z/N, including all initial cases.
- Major outbreak: 1[Z/N >= 0.10] in the demonstration.
- Peak prevalence: max_t I(t)/N, including t=0.
- Time to peak: earliest event time attaining that maximum; zero is valid.
- Duration: time of the final recovery, with no right censoring.
- Conditional size: mean Z/N among major outbreaks, accompanied by its count.

For graph g and epidemic replicate r, write y_gr for an outcome. With R fixed
replicates per graph, compute ybar_g=(1/R)sum_r y_gr. The ensemble mean is
(1/G)sum_g ybar_g. Bootstrap G graph means with replacement and use the 2.5th and
97.5th percentiles. A graph block is the independent sampling unit. Resampling
individual nodes or treating all epidemics on the same graph as independent
network realizations would overstate the amount of network evidence.

For paired networks use d_g=ybar_g,rewired-ybar_g,WS and bootstrap d_g. This
estimates the difference for this generator and randomization procedure. All
intervals are pointwise and exploratory, especially when there are only eight
graph blocks. Zero-width intervals at an observed all-zero/all-one outcome
do not establish certainty about the underlying probability.

## 8. Useful exact checks

For two connected nodes and one index case, the probability both are ever
infected is exactly T. With beta=0, no secondary infection is possible.
Infection cannot leave the initial nodes' connected components. S+I+R=N must
hold at every event, S cannot increase, and R cannot decrease.

If beta and gamma are both multiplied by a positive constant c, every event
choice has the same probability and every waiting time is divided by c. Using
the same random seed must therefore preserve the entire state sequence and
rescale its times by 1/c. These are independent scientific checks of the
implementation, not just checks that functions return a particular data type.
