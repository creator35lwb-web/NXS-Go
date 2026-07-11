# RNA LLM Agent Trial — Game Transcript

- RNA seat: Noise (moves second)
- Opponent: greedy_isolation as Signal
- Map: default | Horizon: 60 turns
- Result: Noise (source isolation) after 58 turns
- Final margin (Signal-Noise): -46.8

## Moves

**1. (turn 1) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 282.0, "y": 380.0}` (margin 2.0)
   - event: Signal SYNCH node 2. Signal placed node 2. It connected to node(s) [0], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**2. (turn 2) RNA(Noise)** `{"type": "SYNCH", "x": 838.0, "y": 380.0}` (margin 0.0)
   - RNA reasoning: Forward anchor at (838,380) directly on Greedy's approach lane. It also physically blocks his future synch spots near y=380 via the 36px min-spacing rule. I will triangulate behind it next so it always has 2+ own neighbors - Greedy only counter-routes into weakly-backed nodes (bonus condition <=1 same-owner neighbors), so a braced wall denies him profitable defense.
   - event: Noise SYNCH node 3. Noise placed node 3. It connected to node(s) [1], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**3. (turn 3) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 414.0, "y": 380.0}` (margin 2.0)
   - event: Signal SYNCH node 4. Signal placed node 4. It connected to node(s) [2], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**4. (turn 4) RNA(Noise)** `{"type": "SYNCH", "x": 876.66, "y": 473.34}` (margin 0.0)
   - RNA reasoning: Triangle completion (876,473) linking Source n1 AND anchor n3: n3 is now double-backed so Greedy's counter-route into it scores 0.8-0.9 < 1.0 synch value and he will ignore it. His straight-lane spot (810,380) is spacing-blocked, so he must flank diagonally; this node holds the south flank where his angle-order sends him first.
   - event: Noise SYNCH node 5. Noise placed node 5. It connected to node(s) [1, 3], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**5. (turn 5) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 546.0, "y": 380.0}` (margin 2.0)
   - event: Signal SYNCH node 6. Signal placed node 6. It connected to node(s) [4], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**6. (turn 6) RNA(Noise)** `{"type": "SYNCH", "x": 744.66, "y": 473.34}` (margin 0.0)
   - RNA reasoning: Forward gate W(744,473): (1) spacing-blocks his south flank spot (771,473) which his angle-order preferred; (2) his forced next tip (678,380) lands 114px from W, creating MY attack edge onto his chain tip; (3) W links n3+n5 so it is double-backed and Greedy's counter-route value stays 0.8 < 1.0 synch, meaning he will not defend. Trap is set: route W->tip, he ignores it, pulse captures the tip and cascades whatever hangs off it.
   - event: Noise SYNCH node 7. Noise placed node 7. It connected to node(s) [3, 5], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**7. (turn 7) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 678.0, "y": 380.0}` (margin 2.0)
   - event: Signal SYNCH node 8. Signal placed node 8. It connected to node(s) [6, 7], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**8. (turn 8) RNA(Noise)** `{"type": "ROUTE", "a": 7, "b": 8, "from_id": 7, "to_id": 8}` (margin 1.2)
   - RNA reasoning: Spring the trap: ROUTE 7->8. His tip n8 has defense 0, so incoming 1 > 0 makes it capturable on my next PULSE. Greedy's best counter (overwrite 8->7) scores 0.8 because n7 is double-backed, less than his 1.0 synch, so he should ignore the threat and keep expanding - likely (771,287) north flank, which will hang solely off n8 and die in the same cascade when I take n8.
   - event: Noise AI ROUTE 7->8. Agent selected a legal route action through the formal AI arena.

**9. (turn 9) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 771.34, "y": 286.66}` (margin 3.2)
   - event: Signal SYNCH node 9. Signal placed node 9. It connected to node(s) [3, 8], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**10. (turn 10) RNA(Noise)** `{"type": "ROUTE", "a": 3, "b": 9, "from_id": 3, "to_id": 9}` (margin 2.4)
   - RNA reasoning: Widen before harvesting: ROUTE 3->9 makes n9 capturable too (inc 1 > def 0). One PULSE next turn takes n8 AND n9 together - n8 connects to me via n7, n9 via n3, so both become live Noise nodes instead of letting n9 black out. Greedy still has no counter worth 1.0: overwrites 9->3 / 8->7 score 0.8 since n3 and n7 are multi-backed. Watching his likely intrusion at (903,287) next to my Source - source defense is 2, one route cannot threaten it.
   - event: Noise AI ROUTE 3->9. Agent selected a legal route action through the formal AI arena.

**11. (turn 11) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 903.34, "y": 286.66}` (margin 4.4)
   - event: Signal SYNCH node 10. Signal placed node 10. It connected to node(s) [1, 3, 9], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**12. (turn 12) RNA(Noise)** `{"type": "ROUTE", "a": 3, "b": 10, "from_id": 3, "to_id": 10}` (margin 3.6)
   - RNA reasoning: Extend the harvest: ROUTE 3->10. Now n8, n9, n10 are all capturable in a single PULSE, and each becomes a live Noise node (n8 via n7, n9 and n10 via n3). His whole north intrusion chain roots through n9 - anything he adds hanging off n10 this turn blacks out in the same cascade. He still cannot respond profitably: route into my Source scores 0.4 (it has 2 own neighbors, no weak-target bonus), overwrites score 0.8, synch stays 1.0.
   - event: Noise AI ROUTE 3->10. Agent selected a legal route action through the formal AI arena.

**13. (turn 13) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 903.34, "y": 418.66}` (margin 5.6)
   - event: Signal SYNCH node 11. Signal placed node 11. It connected to node(s) [1, 3, 5, 10], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**14. (turn 14) RNA(Noise)** `{"type": "ROUTE", "a": 1, "b": 11, "from_id": 1, "to_id": 11}` (margin 4.8)
   - RNA reasoning: ROUTE 1->11: dual purpose. It makes n11 the fourth simultaneous capture target, and an outgoing route from my Source raises Source defense 2->3, pre-hardening it against any future 3-route convergence. His entire intrusion 8-9-10-11 is now one PULSE from flipping to Noise, and whatever he synchs hanging off n11 this turn joins the blackout cascade.
   - event: Noise AI ROUTE 1->11. Agent selected a legal route action through the formal AI arena.

**15. (turn 15) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 996.68, "y": 325.32}` (margin 6.8)
   - event: Signal SYNCH node 12. Signal placed node 12. It connected to node(s) [1, 10, 11], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**16. (turn 16) RNA(Noise)** `{"type": "ROUTE", "a": 1, "b": 12, "from_id": 1, "to_id": 12}` (margin 6.0)
   - RNA reasoning: ROUTE 1->12: fifth stake. n12's only Signal-neighbors (n10, n11) are already marked, so it flips live to me in the harvest instead of merely blacking out. Source defense now 4. Farming rule I am following: keep converting his chain while each new node stays edge-reachable from my mesh and he has no pulse threat; cash out the moment his tail escapes my connection radius.
   - event: Noise AI ROUTE 1->12. Agent selected a legal route action through the formal AI arena.

**17. (turn 17) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 1035.34, "y": 418.66}` (margin 8.0)
   - event: Signal SYNCH node 13. Signal placed node 13. It connected to node(s) [1, 11, 12], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**18. (turn 18) RNA(Noise)** `{"type": "ROUTE", "a": 1, "b": 13, "from_id": 1, "to_id": 13}` (margin 7.2)
   - RNA reasoning: ROUTE 1->13: sixth and final stake (Source defense now 5). Harvest comes next turn regardless - six captures plus cascade of whatever he places this turn, all of which hangs off already-staked nodes. Stopping the farm here deliberately: the trial should demonstrate decisive conversion, not just margin inflation, and the post-harvest board gives me forward posts on his rebuild lane plus 40 turns to hunt his Source for the isolation win.
   - event: Noise AI ROUTE 1->13. Agent selected a legal route action through the formal AI arena.

**19. (turn 19) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 942.0, "y": 325.32}` (margin 9.2)
   - event: Signal SYNCH node 14. Signal placed node 14. It connected to node(s) [1, 3, 10, 11, 12, 13], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**20. (turn 20) RNA(Noise)** `{"type": "PULSE"}` (margin -12.0)
   - RNA reasoning: HARVEST: one PULSE captures n8,n9,n10,n11,n12,n13 (all incoming 1 > defense 0). Every captured node connects back to my Source, so all six flip live to Noise. n14 loses all four of its Signal-neighbors in the same resolution and blacks out - the isolation cascade. Signal drops from 11 live to 4; his frontier resets 300px west while I hold forward posts n8/n9 directly on his rebuild lane. Now begins the Source hunt with 41 turns of horizon.
   - event: Noise pressure beats node 8. Node 8 is vulnerable: incoming pressure 1 > defense 0. This is the lesson of PULSE: do not attack everywhere; focus pressure where the opponent has fewer exits than your incoming signal.
   - event: Noise pressure beats node 9. Node 9 is vulnerable: incoming pressure 1 > defense 0. This is the lesson of PULSE: do not attack everywhere; focus pressure where the opponent has fewer exits than your incoming signal.
   - event: Noise pressure beats node 10. Node 10 is vulnerable: incoming pressure 1 > defense 0. This is the lesson of PULSE: do not attack everywhere; focus pressure where the opponent has fewer exits than your incoming signal.
   - event: Noise pressure beats node 11. Node 11 is vulnerable: incoming pressure 1 > defense 0. This is the lesson of PULSE: do not attack everywhere; focus pressure where the opponent has fewer exits than your incoming signal.
   - event: Noise pressure beats node 12. Node 12 is vulnerable: incoming pressure 1 > defense 0. This is the lesson of PULSE: do not attack everywhere; focus pressure where the opponent has fewer exits than your incoming signal.
   - event: Noise pressure beats node 13. Node 13 is vulnerable: incoming pressure 1 > defense 0. This is the lesson of PULSE: do not attack everywhere; focus pressure where the opponent has fewer exits than your incoming signal.
   - event: Noise PULSE captured 6 node(s). Noise captured node(s) [8, 9, 10, 11, 12, 13]. Routes touching captured nodes were cleared so the new topology can be recalculated. After a capture, check whether a whole branch has lost its Source path.
   - event: Isolation blackout removed 1 node(s). 1 node(s) had no same-owner path back to their Source after the action, so they went dark. This is the heart of NXS-Go: the strongest move is often not capturing many nodes, but cutting the bridge that keeps them alive.

**21. (turn 21) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 639.34, "y": 473.34}` (margin -10.0)
   - event: Signal SYNCH node 15. Signal placed node 15. It connected to node(s) [6, 7, 8], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**22. (turn 22) RNA(Noise)** `{"type": "ROUTE", "a": 6, "b": 8, "from_id": 8, "to_id": 6}` (margin -10.8)
   - RNA reasoning: Wave 2 begins: ROUTE 8->6 from my captured forward post. n6 (defense 0) is the articulation node holding his new n15 - staking the bridge, not the leaf. Next: stake n15 from n8 as well, then one PULSE takes both and resets his frontier all the way back to n4 (414,380). Meanwhile his own placements keep feeding nodes into my capture radius; my westward march toward his Source starts from post n8.
   - event: Noise AI ROUTE 8->6. Agent selected a legal route action through the formal AI arena.

**23. (turn 23) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 732.68, "y": 380.0}` (margin -8.8)
   - event: Signal SYNCH node 16. Signal placed node 16. It connected to node(s) [3, 7, 8, 9, 15], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**24. (turn 24) RNA(Noise)** `{"type": "ROUTE", "a": 9, "b": 16, "from_id": 9, "to_id": 16}` (margin -9.6)
   - RNA reasoning: ROUTE 9->16: third stake of wave 2. His chain is now 6(staked)-15-16(staked) with n16 hanging solely off n15. Next turn I stake n15 or pulse directly; taking 6+15+16 together nets three live Noise nodes in his old center lane and resets his frontier to n4. He keeps feeding the pocket because his synch sort chases my Source coordinates regardless of survivability.
   - event: Noise AI ROUTE 9->16. Agent selected a legal route action through the formal AI arena.

**25. (turn 25) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 826.02, "y": 473.34}` (margin -7.6)
   - event: Signal SYNCH node 17. Signal placed node 17. It connected to node(s) [3, 5, 7, 11, 16], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**26. (turn 26) RNA(Noise)** `{"type": "ROUTE", "a": 5, "b": 17, "from_id": 5, "to_id": 17}` (margin -8.4)
   - RNA reasoning: ROUTE 5->17: the efficient stake. With 6, 16, 17 marked, n15 needs no route at all - both of its Signal-neighbors flip in the pulse, so isolation does my fourth capture for me. This is the game's core lesson working in my favor: cutting connectivity beats adding pressure.
   - event: Noise AI ROUTE 5->17. Agent selected a legal route action through the formal AI arena.

**27. (turn 27) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 919.36, "y": 380.0}` (margin -6.4)
   - event: Signal SYNCH node 18. Signal placed node 18. It connected to node(s) [1, 3, 5, 10, 11, 12, 13, 17], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**28. (turn 28) RNA(Noise)** `{"type": "ROUTE", "a": 1, "b": 18, "from_id": 1, "to_id": 18}` (margin -7.2)
   - RNA reasoning: ROUTE 1->18 (Source defense back to 3). Wave 2 fully staked: 6, 16, 17, 18 all at incoming 1 vs defense 0, and n15 cascades when 6/16 flip. Harvest next turn: five more nodes, his network reduced to Source-2-4. He has now donated eleven nodes to chains that route through nodes I control.
   - event: Noise AI ROUTE 1->18. Agent selected a legal route action through the formal AI arena.

**29. (turn 29) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 1051.36, "y": 380.0}` (margin -5.2)
   - event: Signal SYNCH node 19. Signal placed node 19. It connected to node(s) [1, 12, 13, 18], so it stayed alive through Source connectivity. Good SYNCH moves extend reach without breaking the chain back to your Source.

**30. (turn 30) RNA(Noise)** `{"type": "PULSE"}` (margin -22.0)
   - RNA reasoning: HARVEST wave 2: PULSE captures 6, 16, 17, 18 - and isolation finishes the job, blacking out BOTH n15 (west) and n19 (east) whose only Signal-neighbors flip in this resolution. Six nodes for four routes. Chose immediate harvest over staking n19 because a far-east node is worth less than a tempo: n6 at (546,380) becomes my westmost post, edge-adjacent to his n4, and the Source hunt begins - his network is down to Source-2-4.
   - event: Noise pressure beats node 17. Node 17 is vulnerable: incoming pressure 1 > defense 0. This is the lesson of PULSE: do not attack everywhere; focus pressure where the opponent has fewer exits than your incoming signal.
   - event: Noise pressure beats node 18. Node 18 is vulnerable: incoming pressure 1 > defense 0. This is the lesson of PULSE: do not attack everywhere; focus pressure where the opponent has fewer exits than your incoming signal.
   - event: Noise PULSE captured 4 node(s). Noise captured node(s) [6, 16, 17, 18]. Routes touching captured nodes were cleared so the new topology can be recalculated. After a capture, check whether a whole branch has lost its Source path.
   - event: Isolation blackout removed 2 node(s). 2 node(s) had no same-owner path back to their Source after the action, so they went dark. This is the heart of NXS-Go: the strongest move is often not capturing many nodes, but cutting the bridge that keeps them alive.

**31. (turn 31) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 507.34, "y": 473.34}` (margin -20.0)

**32. (turn 32) RNA(Noise)** `{"type": "ROUTE", "a": 4, "b": 6, "from_id": 6, "to_id": 4}` (margin -20.8)
   - RNA reasoning: Source hunt, step 1: ROUTE 6->4 from my new westmost post. n4 is the articulation holding n20, so the pulse after this captures n4 live and blacks out n20 for free. Then n4 gives me the edge onto n2, and n2 is adjacent to his Source. Kill plan: capture 4 (cascade 20), capture 2, synch the ring spots (189,287) and (189,473), three routes into his Source (defense 2, he never routes out), pulse - source isolation around turn 49 of 60.

**33. (turn 33) greedy_isolation(Signal)** `{"type": "ROUTE", "a": 4, "b": 6, "from_id": 4, "to_id": 6}` (margin -19.2)

**34. (turn 34) RNA(Noise)** `{"type": "ROUTE", "a": 6, "b": 8, "from_id": 6, "to_id": 8}` (margin -20.0)
   - RNA reasoning: Honest error and recovery: I staked FROM a weakly-backed node (n6 has one own-neighbor), which made his overwrite 4->6 worth 1.3 - his first route of the game - and left n6 capturable. Fix: ROUTE 6->8 raises n6 defense to 1 (incoming 1 is no longer greater). From here his remaining options at n6 all score 0.9 or less, so he reverts to feeding. Revised kill plan: abandon the contested n4 lane, march the north ring instead - synch (452,287), (320,287), (188,287), (227,380), (134,473), three routes into his Source, pulse for isolation around turn 51.

**35. (turn 35) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 639.34, "y": 473.34}` (margin -18.0)

**36. (turn 36) RNA(Noise)** `{"type": "SYNCH", "x": 452.66, "y": 286.66}` (margin -20.0)
   - RNA reasoning: Ring march step 1: SYNCH (452,287), the north lane. It gets an edge to his n4 but his route into a fresh leaf scores 0.9 < 1.0, so it stays untouched. Two more hops reach (188,287), the first of three Source-adjacent ring positions.

**37. (turn 37) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 732.68, "y": 566.68}` (margin -18.0)

**38. (turn 38) RNA(Noise)** `{"type": "SYNCH", "x": 320.66, "y": 286.66}` (margin -20.0)
   - RNA reasoning: Ring march step 2: SYNCH (320,287). Edges form to his n2 and n4 - useful later as extra route anchors - and the next hop reaches the Source-adjacent spot (188,287). He keeps feeding his south chain (n23 off n21), which changes nothing: his additions hang off feeds I can cascade any time.

**39. (turn 39) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 864.68, "y": 566.68}` (margin -18.0)

**40. (turn 40) RNA(Noise)** `{"type": "SYNCH", "x": 188.66, "y": 286.66}` (margin -20.0)
   - RNA reasoning: Ring position 1 of 3: SYNCH (188,287), 101px from his Source - the edge to n0 now exists. He is building a southern arc toward my corner (n21, n23, n25), which cannot reach a win: his nodes there hang in chains adjacent to my mesh, and horizon margin is already -18. Two more ring nodes and the isolation math closes: 3 routes in vs defense 2.

**41. (turn 41) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 958.02, "y": 473.34}` (margin -18.0)

**42. (turn 42) RNA(Noise)** `{"type": "SYNCH", "x": 227.32, "y": 380.0}` (margin -20.0)
   - RNA reasoning: Ring position 2 of 3: SYNCH (227,380), 77px from his Source, double-backed by n24 and n26. Third position is (188,418) next turn. His feeds are now orbiting MY Source (n27 at 958,473) - with no routes and Source defense 2 he cannot convert them into anything before turn 60.

**43. (turn 43) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 958.02, "y": 341.34}` (margin -18.0)

**44. (turn 44) RNA(Noise)** `{"type": "SYNCH", "x": 188.66, "y": 418.66}` (margin -20.0)
   - RNA reasoning: Ring position 3 of 3: SYNCH (188,418), 54px from his Source, linked to both other ring nodes. The noose is complete: n26, n28, and this node all hold edges to n0. Three route turns, then PULSE - incoming 3 beats Source defense 2. His mirror-ring around my Source stays inert because Greedy never spends 0.4-value route turns.

**45. (turn 45) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 1051.36, "y": 380.0}` (margin -18.0)

**46. (turn 46) RNA(Noise)** `{"type": "ROUTE", "a": 0, "b": 26, "from_id": 26, "to_id": 0}` (margin -18.8)
   - RNA reasoning: Noose 1/3: ROUTE 26->0. Source incoming 1 vs defense 2. His overwrite 0->26 would score 0.8 (n26 has three own neighbors), below his 1.0 synch, so the pressure stays.

**47. (turn 47) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 958.02, "y": 286.66}` (margin -16.8)

**48. (turn 48) RNA(Noise)** `{"type": "ROUTE", "a": 0, "b": 28, "from_id": 28, "to_id": 0}` (margin -17.6)
   - RNA reasoning: Noose 2/3: ROUTE 28->0. Source incoming 2 vs defense 2 - one short of capture, by design. He has four nodes ringing MY Source now but zero routes among them; the eval that made him unbeatable on offense makes him incapable of finishing.

**49. (turn 49) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 958.02, "y": 418.66}` (margin -15.6)

**50. (turn 50) RNA(Noise)** `{"type": "ROUTE", "a": 0, "b": 30, "from_id": 30, "to_id": 0}` (margin -16.4)
   - RNA reasoning: Noose 3/3: ROUTE 30->0. Source incoming 3 vs defense 2 - the capture condition is met. Unless he defends this exact turn (he will not: an outgoing route from his Source scores 0.4), the next PULSE takes his Source and the game ends by source isolation.

**51. (turn 51) greedy_isolation(Signal)** `{"type": "ROUTE", "a": 0, "b": 26, "from_id": 0, "to_id": 26}` (margin -14.8)

**52. (turn 52) RNA(Noise)** `{"type": "ROUTE", "a": 2, "b": 28, "from_id": 28, "to_id": 2}` (margin -15.6)
   - RNA reasoning: Decapitation stake: ROUTE 28->2. n2 is the articulation for his ENTIRE network - nodes 4, 20, 21, 23, 25, 27, 29, 31, 32, 33 all root through it. His defensive overwrites at the Source do not protect n2 (defense 0), and n28 has three own-neighbors so countering me is still only 0.8. Pulse next turn: one capture, ten cascades, his network reduced to a bare Source. Then I rebuild the noose against an opponent with no board left.

**53. (turn 53) greedy_isolation(Signal)** `{"type": "PULSE"}` (margin -12.4)

**54. (turn 54) RNA(Noise)** `{"type": "PULSE"}` (margin -36.4)
   - RNA reasoning: PULSE the decapitation: n2 falls (incoming 1 > defense 0) and his entire body cascades - nodes 4, 20, 21, 23, 25, 27, 29, 31, 32, 33 all lose their only path to Source. My scoring of this exchange: I lost n26 to his counterattack (my error - I left his 0->26 route unanswered for two turns), traded for his whole network. After this: attempt the isolation kill via n26 recapture; if his noose-erosion outpaces it, the horizon win is already banked.

**55. (turn 55) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 282.0, "y": 193.32}` (margin -34.4)

**56. (turn 56) RNA(Noise)** `{"type": "ROUTE", "a": 0, "b": 2, "from_id": 2, "to_id": 0}` (margin -35.2)
   - RNA reasoning: The final route: 2->0 from his old chain node, now mine. Source incoming 3 vs defense 2 - and his own capture of n26 cleared his defensive route 0->26, because captures wipe every route touching the captured node, including the capturer's own. His counterattack disarmed his Source. Post-collapse his board is tiny, so synch (1.0) re-enters his candidate cap and he will not defend. PULSE next turn ends it by source isolation.

**57. (turn 57) greedy_isolation(Signal)** `{"type": "SYNCH", "x": 414.0, "y": 193.32}` (margin -33.2)

**58. (turn 58) RNA(Noise)** `{"type": "PULSE"}` (margin -46.8)
   - RNA reasoning: The killing pulse. Three routes converge on his Source - incoming 3 beats defense 2. Connection is life. Isolation is defeat.
