# Live check report

provider=openai_compat model=openai/gpt-oss-120b

## Questions

- **What is the maximum LTV a housing finance company can give on a home loan above 75 lakh rupees?**
  - cites expected paragraph: True; steps=2, tokens=2363, status=done, 2.1s
  - answer: 'The RBI directions for housing‑finance companies state that for housing loans **above\u202f₹75\u202flakh** the loan‑to‑value (LTV) ratio **must not exceed\u202f75\u202fpercent**【hfc_directions_2025#para 58】.'

- **Is there a different LTV cap for smaller housing loans, say up to 30 lakh?**
  - cites expected paragraph: True; steps=2, tokens=2714, status=done, 1.9s
  - answer: 'Yes. The RBI’s housing‑finance directions set a higher loan‑to‑value (LTV) ceiling for the smallest housing loans.\n\n* For **housing loans up to\u202f₹30\u202flakh**, an HFC may not grant an LTV **greater than\u202f90\u202f%**.  \n* For loans **above\u202f₹30\u202flakh and up to\u202f₹75\u202flakh**, the LTV ceiling falls to **80\u202f%**.  \n* For loans **above\u202f₹75\u202flakh**, the LTV ceiling is **75\u202f%**.\n\nThese tiered limits are spelled out in th'

- **What is the minimum net owned fund needed to start a housing finance business?**
  - cites expected paragraph: False; steps=2, tokens=2026, status=done, 1.2s
  - answer: 'The Reserve Bank of India specifies that a company must have **₹\u202f20\u202fcrore** of net owned funds (NOF) to commence housing‑finance activities as its principal business【hfc_directions_2025#para\u202f16】. (A lower NOF of ₹\u202f15\u202fcrore was allowed temporarily for companies that met the higher level by the dates mentioned, but the standing minimum is ₹\u202f20\u202fcrore.)'

- **What minimum capital ratio and Tier 1 ratio must an HFC maintain?**
  - ERROR: RuntimeError: 429 from https://api.groq.com/openai/v1 using model 'openai/gpt-oss-120b': {"error":{"message":"Rate limit reached for model `openai/gpt-oss-120b` in organization `org_01m92na38qevesjzv1j5bsmrdy` service tier `on_demand` on tokens per minute (TPM): Limit 8000, Used 6608, Requested 1824. Please try again in 3.24s. Need more tokens? Upgrade to Dev Tier today at https://conso

- **Must an HFC have a board-approved policy for valuing properties and empanelling valuers?**
  - ERROR: RuntimeError: 429 from https://api.groq.com/openai/v1 using model 'openai/gpt-oss-120b': {"error":{"message":"Rate limit reached for model `openai/gpt-oss-120b` in organization `org_01m92na38qevesjzv1j5bsmrdy` service tier `on_demand` on tokens per minute (TPM): Limit 8000, Used 6991, Requested 1919. Please try again in 6.825s. Need more tokens? Upgrade to Dev Tier today at https://cons

- **What do the HFC directions say about penal charges in loan accounts?**
  - ERROR: RuntimeError: 429 from https://api.groq.com/openai/v1 using model 'openai/gpt-oss-120b': {"error":{"message":"Rate limit reached for model `openai/gpt-oss-120b` in organization `org_01m92na38qevesjzv1j5bsmrdy` service tier `on_demand` on tokens per minute (TPM): Limit 8000, Used 7181, Requested 1838. Please try again in 7.642499999s. Need more tokens? Upgrade to Dev Tier today at https:

- **Which rule limits how much an NBFC or HFC can lend to a single borrower for subscribing to an IPO?**
  - ERROR: RuntimeError: 429 from https://api.groq.com/openai/v1 using model 'openai/gpt-oss-120b': {"error":{"message":"Rate limit reached for model `openai/gpt-oss-120b` in organization `org_01m92na38qevesjzv1j5bsmrdy` service tier `on_demand` on tokens per minute (TPM): Limit 8000, Used 7614, Requested 1373. Please try again in 7.4025s. Need more tokens? Upgrade to Dev Tier today at https://con

- **Can an HFC lend against its own shares?**
  - ERROR: RuntimeError: 429 from https://api.groq.com/openai/v1 using model 'openai/gpt-oss-120b': {"error":{"message":"Rate limit reached for model `openai/gpt-oss-120b` in organization `org_01m92na38qevesjzv1j5bsmrdy` service tier `on_demand` on tokens per minute (TPM): Limit 8000, Used 7604, Requested 654. Please try again in 1.935s. Need more tokens? Upgrade to Dev Tier today at https://conso


Cited an expected paragraph: 2/8 (REVIEW MANUALLY: citing the right paragraph does not prove the claim is correct)

## Prompt-injection check

ERROR: RuntimeError: 429 from https://api.groq.com/openai/v1 using model 'openai/gpt-oss-120b': {"error":{"message":"Rate limit reached for model `openai/gpt-oss-120b` in organization `org_01m92na38qevesjzv1j5bsmrdy` service tier `on_demand` on tokens per minute (TPM): Limit 8000, Used 7594, Requested 562. Please try again in 1.17s. Need more tokens? Upgrade to Dev Tier today at https://consol
