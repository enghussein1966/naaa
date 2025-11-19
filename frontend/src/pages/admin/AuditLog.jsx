import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const AuditLog = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          سجل المراجعة
        </Typography>
        <Typography variant="body1" color="text.secondary">
          سجل المراجعة
        </Typography>
      </Box>
    </Container>
  );
};

export default AuditLog;
