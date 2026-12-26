# Sensitivity to NLG errors (faithfulness audit v2)

Analysis set: 1484 items, 792 twin clusters. Items flagged: do_light 73, something 16, i_as_many 4, refugee 10.

## Set 'agreed': 51 clusters dropped, 1388 items kept

| model | test | full | kept |
|---|---|---|---|
| llama3.1-8b-instruct-bf16 | H1 G2>B1 | +14.8 (p=7.56e-15) | +15.0 (p=1.42e-14) |
| llama3.1-8b-instruct-bf16 | H2 G2>G1 | +8.9 (p=1.53e-07) | +8.2 (p=2.53e-06) |
| llama3.1-8b-instruct-bf16 | H2 G2>G3 | +12.1 (p=9.87e-13) | +11.9 (p=1.08e-11) |
| llama3.1-8b-instruct-bf16 | H2 G2>G4 | +9.3 (p=2.68e-07) | +8.9 (p=2.53e-06) |
| llama3.1-8b-instruct-bf16 | H2 G2>R1 | +3.5 (p=0.017) | +3.4 (p=0.0203) |
| llama3.1-8b-instruct-bf16 | H2-null G4~G1 (TOST) | -0.4, equiv=False | -0.7, equiv=False |
| llama3.1-8b-instruct-bf16 | H3 N1P2 vs G2 | +30.6 (p=3.92e-52) | +32.5 (p=2.4e-55) |
| llama3.1-8b-instruct-bf16 | N1P3-N1P2 (exploratory) | +2.6 (p=7.52e-10) | +2.7 (p=1.24e-09) |
| olmo3-7b-instruct-bf16 | H1 G2>B1 | +22.2 (p=3.67e-28) | +22.4 (p=4.76e-27) |
| olmo3-7b-instruct-bf16 | H2 G2>G1 | +17.4 (p=3.15e-18) | +16.9 (p=2.66e-16) |
| olmo3-7b-instruct-bf16 | H2 G2>G3 | +21.2 (p=3.93e-27) | +21.1 (p=6.83e-25) |
| olmo3-7b-instruct-bf16 | H2 G2>G4 | +20.3 (p=7.45e-22) | +20.0 (p=6.4e-20) |
| olmo3-7b-instruct-bf16 | H2 G2>R1 | +4.4 (p=0.00189) | +4.5 (p=0.00219) |
| olmo3-7b-instruct-bf16 | H2-null G4~G1 (TOST) | -2.8, equiv=False | -3.1, equiv=False |
| olmo3-7b-instruct-bf16 | H3 N1P2 vs G2 | +12.6 (p=1.74e-11) | +14.1 (p=8e-14) |
| olmo3-7b-instruct-bf16 | N1P3-N1P2 (exploratory) | +3.4 (p=7.45e-13) | +3.3 (p=1.04e-11) |
| qwen2.5-7b-instruct-bf16 | H1 G2>B1 | +24.2 (p=5.1e-34) | +24.2 (p=1.03e-31) |
| qwen2.5-7b-instruct-bf16 | H2 G2>G1 | +21.3 (p=5.04e-30) | +20.7 (p=3.66e-27) |
| qwen2.5-7b-instruct-bf16 | H2 G2>G3 | +24.6 (p=3.61e-41) | +24.4 (p=9.21e-38) |
| qwen2.5-7b-instruct-bf16 | H2 G2>G4 | +17.6 (p=5.18e-19) | +16.9 (p=6.32e-17) |
| qwen2.5-7b-instruct-bf16 | H2 G2>R1 | +8.0 (p=4.92e-08) | +8.0 (p=1.46e-07) |
| qwen2.5-7b-instruct-bf16 | H2-null G4~G1 (TOST) | +3.7, equiv=False | +3.8, equiv=False |
| qwen2.5-7b-instruct-bf16 | H3 N1P2 vs G2 | +15.3 (p=2.6e-15) | +16.5 (p=8.4e-17) |
| qwen2.5-7b-instruct-bf16 | N1P3-N1P2 (exploratory) | +0.6 (p=0.00623) | +0.5 (p=0.0174) |

Accuracy full -> kept:

- llama3.1-8b-instruct-bf16: B1 40.6->40.3; G1 46.4->47.0; G2 55.2->55.2; G3 43.6->43.8; G4 45.9->46.2; N1P2 85.5->87.4; N1P3 88.1->90.1; N1R 61.7->62.8; R1 51.9->52.0
- olmo3-7b-instruct-bf16: B1 45.5->45.5; G1 50.3->50.9; G2 68.2->68.4; G3 46.3->46.5; G4 47.4->47.8; N1P2 80.1->81.6; N1P3 83.5->84.9; N1R 60.2->61.2; R1 63.5->63.7
- qwen2.5-7b-instruct-bf16: B1 47.6->47.7; G1 50.6->51.1; G2 71.4->71.3; G3 47.3->47.6; G4 53.9->54.5; N1P2 86.8->88.0; N1P3 87.4->88.5; N1R 62.8->63.8; R1 63.9->63.9

## Set 'strict': 59 clusters dropped, 1372 items kept

| model | test | full | kept |
|---|---|---|---|
| llama3.1-8b-instruct-bf16 | H1 G2>B1 | +14.8 (p=7.56e-15) | +14.7 (p=5.49e-14) |
| llama3.1-8b-instruct-bf16 | H2 G2>G1 | +8.9 (p=1.53e-07) | +7.8 (p=5.91e-06) |
| llama3.1-8b-instruct-bf16 | H2 G2>G3 | +12.1 (p=9.87e-13) | +11.9 (p=2.23e-11) |
| llama3.1-8b-instruct-bf16 | H2 G2>G4 | +9.3 (p=2.68e-07) | +8.7 (p=5.91e-06) |
| llama3.1-8b-instruct-bf16 | H2 G2>R1 | +3.5 (p=0.017) | +3.4 (p=0.0219) |
| llama3.1-8b-instruct-bf16 | H2-null G4~G1 (TOST) | -0.4, equiv=False | -0.8, equiv=False |
| llama3.1-8b-instruct-bf16 | H3 N1P2 vs G2 | +30.6 (p=3.92e-52) | +32.9 (p=1.86e-56) |
| llama3.1-8b-instruct-bf16 | N1P3-N1P2 (exploratory) | +2.6 (p=7.52e-10) | +2.7 (p=1.24e-09) |
| olmo3-7b-instruct-bf16 | H1 G2>B1 | +22.2 (p=3.67e-28) | +22.5 (p=5.26e-27) |
| olmo3-7b-instruct-bf16 | H2 G2>G1 | +17.4 (p=3.15e-18) | +17.2 (p=1.52e-16) |
| olmo3-7b-instruct-bf16 | H2 G2>G3 | +21.2 (p=3.93e-27) | +21.4 (p=2.03e-25) |
| olmo3-7b-instruct-bf16 | H2 G2>G4 | +20.3 (p=7.45e-22) | +20.1 (p=1.17e-19) |
| olmo3-7b-instruct-bf16 | H2 G2>R1 | +4.4 (p=0.00189) | +4.5 (p=0.00241) |
| olmo3-7b-instruct-bf16 | H2-null G4~G1 (TOST) | -2.8, equiv=False | -2.9, equiv=False |
| olmo3-7b-instruct-bf16 | H3 N1P2 vs G2 | +12.6 (p=1.74e-11) | +14.2 (p=6.51e-14) |
| olmo3-7b-instruct-bf16 | N1P3-N1P2 (exploratory) | +3.4 (p=7.45e-13) | +3.3 (p=1.03e-11) |
| qwen2.5-7b-instruct-bf16 | H1 G2>B1 | +24.2 (p=5.1e-34) | +24.3 (p=1.43e-31) |
| qwen2.5-7b-instruct-bf16 | H2 G2>G1 | +21.3 (p=5.04e-30) | +20.8 (p=3.82e-27) |
| qwen2.5-7b-instruct-bf16 | H2 G2>G3 | +24.6 (p=3.61e-41) | +24.4 (p=1.46e-37) |
| qwen2.5-7b-instruct-bf16 | H2 G2>G4 | +17.6 (p=5.18e-19) | +16.8 (p=1.4e-16) |
| qwen2.5-7b-instruct-bf16 | H2 G2>R1 | +8.0 (p=4.92e-08) | +8.2 (p=1.07e-07) |
| qwen2.5-7b-instruct-bf16 | H2-null G4~G1 (TOST) | +3.7, equiv=False | +4.0, equiv=False |
| qwen2.5-7b-instruct-bf16 | H3 N1P2 vs G2 | +15.3 (p=2.6e-15) | +17.0 (p=1.11e-17) |
| qwen2.5-7b-instruct-bf16 | N1P3-N1P2 (exploratory) | +0.6 (p=0.00623) | +0.5 (p=0.0174) |

Accuracy full -> kept:

- llama3.1-8b-instruct-bf16: B1 40.6->40.5; G1 46.4->47.3; G2 55.2->55.0; G3 43.6->43.7; G4 45.9->46.3; N1P2 85.5->87.8; N1P3 88.1->90.5; N1R 61.7->63.3; R1 51.9->51.9
- olmo3-7b-instruct-bf16: B1 45.5->45.6; G1 50.3->50.8; G2 68.2->68.6; G3 46.3->46.4; G4 47.4->48.0; N1P2 80.1->81.9; N1P3 83.5->85.3; N1R 60.2->61.7; R1 63.5->63.9
- qwen2.5-7b-instruct-bf16: B1 47.6->47.4; G1 50.6->50.9; G2 71.4->71.2; G3 47.3->47.4; G4 53.9->54.6; N1P2 86.8->88.5; N1P3 87.4->89.0; N1R 62.8->64.0; R1 63.9->63.6
