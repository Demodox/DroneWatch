# Experiment Log

Record actual outcomes here after running the application. Do not fill in assumed accuracy or performance values.

| Experiment | Setup | Metric / observation | Result |
|---|---|---|---|
| Frame interval | Compare 1s, 2s, and 5s sampling on the same clip | Runtime, number of sampled frames, missed brief events | To be measured |
| Prompt structure | Free-form description vs required JSON schema | Valid response rate and completeness | To be measured |
| Context | Evaluate isolated frame rules vs track history | Relevant alerts and repeated alerts | To be measured |
| Rule validation | Restricted-zone, night-gate, normal-activity, empty-frame cases | Expected vs actual alert | To be measured |

## Suggested scenarios

1. Empty scene / no objects.
2. Person visible in a configured authorized zone.
3. Person visible in a configured restricted zone.
4. Vehicle near the main gate during night hours.
5. Person remaining near the main gate for at least the configured loitering duration.
6. Same object appearing in consecutive sampled frames.

For each scenario, save the source clip, expected behavior, observed output, and a screenshot. Clearly state that the prototype is a visual-analysis aid and not a verified access-control system.
