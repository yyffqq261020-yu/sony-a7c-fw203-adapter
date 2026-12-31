# Experimental Spanish / English SD-module localization

See [the bilingual guide](../../docs/LOCALIZATION_ES_EN.md) and [the minimal hardware report](HARDWARE_REPORT.json).

This directory is an offline, modules-only adaptation of [sony-a7c-fw203-es-en](https://github.com/VancisRoda/sony-a7c-fw203-es-en), source commit `305bf9aa19ef133e30b5ad8183e56ede56ca7778`. The module catalogs and translated module bytes are unchanged; the loader's three text slots are omitted from this catalog. It targets the original **ILCE-7C FW 2.03** and the pinned **v1.2.0** adapter release.

The source contribution contains no firmware/module binaries. The builder reads the owner's original release ZIPs as data, verifies their hashes, and generates ten default modules plus two separately packaged optional modules. It never emits a loader, accesses a camera, writes a card, changes a driver, downloads dependencies, or launches an installer. Choose one language on the PC; this is not an in-camera language switch.

One owner reported successful Spanish boot/menu use with eleven SD modules including OpenGate. English physical validation, complete feature coverage and boot-failure recovery remain pending. Use at your own risk; no warranty. Keep the original project's noncommercial terms, attribution and component-specific licenses. This is independent of Sony and not an endorsement by the original maintainers.

Original suite: [waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin). FW 2.03 adaptation: [yyffqq261020-yu/sony-a7c-fw203-adapter](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter). OpenGate: jbera123 and the contributors credited upstream. Required notices are retained in [NOTICE](NOTICE) and `vendor/fw203/`; the root repository licenses remain applicable.
