# Industrial connectors – Phase 2 boundary

This release includes the connector boundary and configuration placeholders only.
No live plant connection is enabled by default.

Before enabling any connector:
1. Complete OT cybersecurity review and network segmentation.
2. Use an approved read-only account and read-only gateway.
3. Confirm tag mapping, units, timestamp source and quality flags.
4. Validate sampling frequency and stale-data behavior.
5. Test against a simulator or isolated test environment.
6. Obtain site engineering and cybersecurity approval.

Do not connect this demo application directly to PLC, DCS, SIS or ESD control networks.
The application does not write setpoints, acknowledge trips, operate equipment or bypass interlocks.
