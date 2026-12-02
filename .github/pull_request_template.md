## Summary

<!-- What changes, and why. Link the issue or request it answers. -->

## Change log

<!-- A change to scope, design, hosting, integrations, data categories or the AI model is notifiable
     (CONTRIBUTING.md, "The compliance pack"): link its entry in compliance/docs/C-02-change-log.md (CL-..).
     Otherwise write "Not notifiable" and say why in a few words. -->

## Tests

<!-- Which of these you ran, with the result; add anything you checked by hand (endpoints, screens, a flow run). -->

- [ ] `python manage.py check`
- [ ] `python manage.py makemigrations --check --dry-run`
- [ ] `python manage.py test` (OK, skipped=1)
- [ ] Deployment kit changed: `shellcheck -S warning` on its scripts, `bash deploy/tests/keys-test.sh`,
      `bash deploy/tests/edge-rehearsal.sh`

## Checklist

- [ ] No secrets, keys, passwords, tokens, `.env` files, databases or collected data in the diff or the commit messages
- [ ] No names of the providers behind the BeeSoft Social API in code, configuration, tests, commit messages or
      technical documents; no direct call to an outside data or AI service (only through `integrations/`)
- [ ] Model changes come with their migrations
- [ ] Tests added or updated for the change in behaviour
- [ ] API changes are reflected in `docs/openapi.yaml`
- [ ] New settings are described in `.env.example` (and `deploy/sentinel.env.example` if production needs them)
- [ ] When behaviour changes: `compliance/FACTS.md` updated first, then the documents that describe it
      (no checklist item marked "Verified"; no approval claimed that was not granted)
