"""Lance tout le projet, une étape après l'autre."""

import market
import metrics
import robustness
import strategy

for step in [market, strategy, metrics, robustness]:
    print(f"\n{step.__doc__}\n")  # la phrase écrite tout en haut du fichier de l'étape
    step.main()
