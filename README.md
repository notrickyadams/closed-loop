# Closed Loop

A DevSecOps pipeline that learns from attacks. Each confirmed attack becomes a
test that runs on every pull request, so the same flaw can't quietly return.

This matters more as AI tools change code faster than people can review it. A
rewrite can remove a security check while the app still looks fine.

## How it works

```mermaid
flowchart LR
    A[Model the threat] --> B[Attack every pull request]
    B --> C[Log who asked for what]
    C --> D[Detect with rules and AI]
    D --> E[A human confirms]
    E --> A
```

| Stage | Where |
|---|---|
| Threat model | `threat-model/threats.yml` |
| Attack tests | `security-tests/` |
| Pull request gate | `.github/workflows/security-gate.yml` |
| Detectors | `detector/` |
| Traffic simulator | `traffic/simulate.py` |

## Data flow and trust boundary

```mermaid
flowchart LR
    U[Customer browser] -- "basket ID + login token" --> API
    API -- "basket" --> U
    subgraph T[Trusted side]
        API[Shop API] -- "find basket" --> DB[(Database)]
        DB -- "basket record" --> API
    end
```

Everything from the browser can be changed by an attacker, so the API must check
who owns the data.

## Results

**The gate** blocked a pull request that removed the T-001 fix. CodeQL reported
no new alerts on the same change.

**The detectors** were tested on 17 simulated users, 7 of them attackers:

| Detector | Attackers caught | False alerts |
|---|---|---|
| Fixed rule | 3 of 7 | 0 |
| AI | 7 of 7 | 0 |

The AI also reported a flaw that was not in the threat model. I confirmed it,
fixed it and added it as T-002. While fixing it, a second page with the same
problem was found and closed too.

## Limitations

- The test is small, and the simulated users were designed for it.
- The two threats are both access control flaws (IDOR).
- Detection runs by hand, and a human reviews every alert.
- The gate only catches attacks that it has a test for.

## Planned next

- Measure how often AI-written changes remove a security check
- Secret and dependency scanning
- OWASP DSOVS ratings before and after
- A private Azure environment defined in Terraform
- Threat model and checks for a second app, arcomage-hd

## Run it

Needs Docker, Python, and a signed-in `claude` command for the AI detector. The
app is vulnerable on purpose, so only run it locally.

```
pip install pytest requests
docker build -t shop .
docker run -d --name shop -p 127.0.0.1:3000:3000 shop
python -m pytest security-tests
python traffic/simulate.py
docker logs shop | python detector/rule_detector.py
docker logs shop | python detector/ai_detector.py
```

## Credits

Built on a fork of [OWASP Juice Shop](https://github.com/juice-shop/juice-shop)
(MIT License). Its original page is in [README-juice-shop.md](README-juice-shop.md).
