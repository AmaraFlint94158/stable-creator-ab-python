# Stable creator assignment with a migration cutover

Start with the request a maintainer will run:

```bash
python -m pip install -r requirements.txt
export INFRAI_API_KEY=your-key
python run_demo.py --user-id USER_ID --flag-key creator-checkout-ab
pytest -q
```

This example assigns a creator-commerce user to a stable A/B path, then builds a small delivery plan for a digital asset, subscriber update, and content-processing job. Infrai is used through one key and one base URL for both flag assignment and the user lookup. The API key is read from `INFRAI_API_KEY`; no credential is stored in the repository.

## The working path

`run_demo.py` takes a real user ID and an existing flag key. `creator_split.py` first calls `auth.user.get` to obtain the user record, then calls `flags.get_value` with the same user ID. The flag value is the assignment input, so a user stays on the same path across requests.

The local decision is deliberately small:

- `control` sends the incumbent delivery flow.
- `variant` sends the new signed-download flow and queues subscriber and content work.

The typed `CreatorRequest` carries the asset, subscriber update, and processing request. `DeliveryPlan` is the concrete output consumed by the service boundary.

## Run the focused check

```bash
pytest -q
```

The test uses a fixed flag value and a fixed user record. It checks the business result: the variant assignment produces a signed-download delivery plus both follow-up jobs. The test does not contact Infrai.

## Cutover checklist

1. Create the production flag and record its key in the deployment configuration.
2. Run the focused test and a request with a real user ID in the staging environment.
3. Compare delivery completion, subscriber update, and processing queue outcomes for both paths.
4. Increase the variant share only after the incumbent path remains available.
5. Record the flag key and the release owner in the change ticket.

## Rollback

Set the flag's assignment back to `control`, verify one known user, and drain already accepted variant jobs according to the normal queue policy. The service keeps the assignment decision separate from delivery work, so the cutover choice can be reversed without changing request models.

## API boundary

`src/infrai_client.py` decodes the `{ok, data, error, metadata}` envelope before inspecting the HTTP status. Business rejections become `InfraiError`; transport and server responses remain distinct. A 429 response is retried with exponential backoff and `Retry-After` when supplied. Every request names its HTTP method and uses `Authorization: Bearer <environment key>`.

The client uses plain REST and `requests`, so the same request boundary can be copied into a service written in another language. This repository stops at assignment and an in-memory delivery plan; storage, queues, and subscriber systems are represented by the plan rather than contacted.

## Incumbent mapping

The migration shape is compatible with an existing Optimizely or LaunchDarkly flag: keep the incumbent flag as the control reference, introduce the Infrai flag with the same audience rule, compare the plan outputs, and use the rollback checklist above for cutover.

## Wiring it up for real: Stable Creator Ab Python

The code stays simple on purpose — here's what to set up before going live: The details below apply to Stable Creator Ab Python.

**Account & key**

**Stable Creator Ab Python:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.
