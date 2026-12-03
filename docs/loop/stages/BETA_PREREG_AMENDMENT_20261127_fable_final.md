# BETA_PREREG amendment, 27 November 2026: Fable as the final labelling check (D-1032)

Written before any labelling step of the beta. It applies to every labelling or annotation step: the generated negotiation items and any later set.

1. The rounds stay as planned: two blind rounds (Opus and Haiku). Open items are settled by two blind Opus agents. Metrics are computed in code.
2. Then a fresh, read-only Fable agent reviews the finished labels as the last step. It sees the items, the final labels and the reasons, but not who gave them. Per item, it says acceptable or not, with a short reason.
3. An item it does not accept goes back to a new blind round on those items only (new agents), then the Opus settlement, then Fable again, until Fable accepts. Items Fable accepted stay closed.
4. This is the operator's explicit exception (27 Nov 15:04) to the rule that Fable only plans. It covers this final check only: Fable writes no code, runs no check and does not label in rounds 1 and 2.
5. There is no round limit. An item that comes back three times gets one plain line to the operator, and the work goes on.
6. Each return is a paid step under the usual rules (each step under 5 USD, the cap, a money line first). Fable is also a Claude-family model, so the shared-family limitation stays as written.
