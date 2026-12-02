class OPCUAReadOnlyAdapter:
    """Integration contract only. Implement with approved endpoint/certificates after OT review."""
    def connect(self):
        raise NotImplementedError("Live OPC UA integration is not enabled in this release.")

    def read_tags(self, tag_ids):
        raise NotImplementedError("Configure and validate a site-approved read-only adapter.")
