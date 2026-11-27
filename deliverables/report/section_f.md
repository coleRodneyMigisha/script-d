# Section (f): Closing

## 1. Acceptance

The replacement UAT sheets dated 27 November 2026 were received from the lecturer and two student testers. The recorded outcomes are incomplete: Tester A marked eight of eleven scenarios Pass; Tester B and the lecturer did not mark scenario outcomes. The lecturer circled **No** when asked whether they could finish without help and identified L15 as the most confusing step. Tester B reported seeing marks and percentages in the Gradebook before release. The observation requires a controlled reproduction before its cause can be confirmed.

The project manager confirms that the lecturer gave **verbal acceptance of the deliverables during the UAT on 27 November 2026**. This is the acceptance decision for the project and is recorded on that basis. The returned lecturer sheet contains feedback but no signature or written acceptance, so the verbal decision is not presented as a signed record. The scenario checkboxes remain incomplete: the sheets do not establish a complete manual UAT pass rate. Tester B's pre-release visibility observation remains documented for transparency and was not silently converted into a pass or erased by the acceptance decision. T45 is recorded Done in the saved Schedule sheet: the lecturer's verbal acceptance and preparation of the handover record are documented. The actual GitHub repository transfer remains scheduled for T52 and has not yet occurred. Evidence: `evidence/2026-11-27/2026-11-27_uat_results-summary.md` and the three v2 PDFs listed there.

## 2. Handover

The repository handover is scheduled to take place with final submission (T52). The GitHub repository has not yet been transferred to the lecturer, and no recipient acknowledgement is claimed. At submission, the actual access/ownership-transfer method, date, final repository revision and acknowledgement must be entered in `docs/handover-record.md`. The verbal acceptance recorded above is separate from this transfer.

## 3. Planned versus actual

- Effort: baseline v1.1 BAC **105.5 h**; final actual effort **67.7453 h**; CPI **1.45**; EAC **72.93 h**; VAC **32.57 h**. The final Progress sheet reports 98.0 h EV, 105.5 h PV, SPI 0.93 and one task late. The 27 November 13:49 EAT snapshot is retained as an interim reading, not the final result.
- Cash: cost baseline **UGX 6,900** (including 15% contingency); recorded actual cash **UGX 1,950**. The expenditure statement identifies UGX 1,400 UAT printing and UGX 550 mobile data. The UGX 550 mobile-data transaction dated 20 November is supported by the screenshot filed on 27 November at `evidence/2026-11-27/2026-11-27_receipt_mobile-data-UGX-550.jpeg`.
- Schedule: M7 deliverable acceptance occurred **Fri 27 Nov 2026**, based on the project manager's confirmation of the lecturer's verbal decision. M8 has **not yet been achieved** because submission and repository handover are still pending. The planned project finish was **Fri 27 Nov 2026**; the submission deadline is **Wed 2 Dec 2026**.

## 4. Lessons learned

The project experienced a one-day loss of work and recovered schedule performance through replanning, protecting critical-path tasks, using the planned reserve and dropping optional work. It also showed the importance of recording change decisions before implementation: CR-02 and CR-03 were built before the decision, while CR-04 and CR-05 followed the decision process.

Testing at different levels found different defects. Hardening, system testing and regression each contributed evidence that unit tests alone could not provide. The replacement UAT sheets also demonstrate why manual feedback must be transcribed faithfully: unmarked scenarios cannot be counted as passes, and a written observation about pre-release result visibility remains a recorded limitation even where the lecturer verbally accepts the deliverables. The lecturer's navigation feedback and the student testers' comments about calendar movement, time-zone wording and registration-number sign-up should remain documented even where no further implementation is approved.

Daily records should be completed at the end of each working day. Missing contemporaneous evidence must remain an explicit limitation rather than being reconstructed as if it had been captured at the time. The full account is in `docs/lessons-learned.md`.

## 5. Archive index

The evidence inventory and coverage limitations are documented in `ARCHIVE-INDEX.md`. It identifies the tracked dated evidence, the 17 and 26 November evidence gaps, the privacy review and the replacement UAT PDFs. T48 was completed on 27 November and is marked Done in the saved Schedule sheet. The index must be checked once more against the final submitted files at T52.
