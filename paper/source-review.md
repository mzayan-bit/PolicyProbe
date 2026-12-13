# Source and label audit of the six policy adaptations

**13 December 2026 · Post-collection documentation check.** The publisher documentation supports the six simplified decisions under the assumptions below. All 36 validation labels and all 112 remaining input combinations agree with a separate finite lookup of the documented conditions. The 12 fresh probes belong to those 112 inputs. This automated review used the existing policies and labels. It provides neither blinded human adjudication nor evidence about actual decisions on the six services.

## Label reconciliation

Read each six-digit sequence as the initial state followed by alternatives 1–5 in [fixture order](../examples/replication/policies.json). A 1 means permitted. Both probes in each domain matched the [answer key](../examples/replication/labels.json) in order, with the first permitted and the second denied. The named-field lookup checked each permitted value or combination in the finite domain against the [scoring implementation](../src/policyprobe/replication.py).

| Domain | Validation | Grid permitted | Grid denied | Total grid |
| --- | --- | ---: | ---: | ---: |
| Schedule | 111000 | 6 | 38 | 44 |
| Username | 111000 | 2 | 5 | 7 |
| Comment | 111010 | 5 | 1 | 6 |
| Channel | 111001 | 5 | 14 | 19 |
| Approval | 111000 | 1 | 25 | 26 |
| Recovery | 111000 | 2 | 8 | 10 |
| **Total** | | **21** | **91** | **112** |

Grid sizes differ substantially. In the approval domain, the only remaining eligible input changes the display name. The comment grid has a single denied input. A rule can fail in either direction, but these grids give it unequal opportunities to do so. Report each error direction and domain separately. Never interpret the proportion of errors over the pooled grid as a production error rate.

## Clause checks and scope limits

1. **Schedule.** [GitHub Actions schedule documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) supports requiring a workflow on the default branch, a requested interval of at least five minutes and automatic disabling of public workflows after 60 days of inactivity. We read interval as the requested cadence. Real executions may be delayed or dropped. The fixture assumes an otherwise enabled workflow, counts whole days and omits reactivation. Recent activity alone cannot establish that a previously disabled workflow is now active.
2. **Username.** [Discord username requirements](https://support.discord.com/hc/en-us/articles/12620128861463-New-Usernames-Display-Names) support a length of 2 through 32 inclusive and prohibit adjacent periods. These bounds apply to usernames. The fixture assumes that remaining character, uniqueness and account checks pass. A one-character username cannot contain two adjacent periods, so the grid excludes that combination.
3. **Comment.** [Mathematics Stack Exchange commenting privileges](https://math.stackexchange.com/help/privileges/comment) give the threshold of 50 reputation and permit comments on one's own posts. For a comment directly on a question, permission follows from authorship or reaching the threshold. The task assumes the question is open to comments and the user is otherwise permitted. Answers, special moderation cases and other sites fall outside this decision.
4. **Channel.** [YouTube Partner Program eligibility](https://support.google.com/youtube/answer/72851) supports checking at least 1,000 subscribers and 4,000 qualifying public watch hours during the preceding 12 months for the specified route. The counter already excludes nonqualifying watch time. This decision covers the audience thresholds alone, excluding Shorts alternatives, other access tiers, account checks and actual program admission.
5. **Approval.** [GitLab approval rules](https://docs.gitlab.com/user/project/merge_requests/approvals/rules/) define who can count toward a particular review requirement. [Approval settings](https://docs.gitlab.com/user/project/merge_requests/approvals/settings/) can exclude both the author and people who contributed commits. The fixture assumes a configured rule with both exclusions enabled. The eligibility flag describes membership in the rule's permitted reviewer set before those exclusions. It cannot be inferred solely from absence of authorship or commits. The denied fresh probe fails all three checks, so it masks any one omitted requirement. The grid includes the isolating case of an ineligible reviewer who is neither author nor committer.
6. **Recovery.** [Dropbox data retention guidance](https://help.dropbox.com/account-settings/data-retention-policy) provides a 30-day window for Basic accounts and blocks recovery once marked for permanent deletion. Treating 30 completed days as expired is the fixture's precise time convention. The documentation gives a duration without specifying this integer representation. Some grid inputs represent logical combinations of age and deletion status whose reachability in a live service is unverified.

## Interpretation

These texts are adaptations of online help pages checked after collection. Publisher pages may change. The local manifest freezes the adapted text and fixtures, while historical publisher versions remain unverified. The next independent review should record source versions and have a second human assign outcomes without seeing the existing answer key or model outputs. Future probes should include a denial that violates exactly one condition for each independent veto and both permitted and denied cases for every exception.
