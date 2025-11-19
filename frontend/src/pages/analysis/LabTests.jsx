import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const LabTests = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          التحاليل المختبرية
        </Typography>
        <Typography variant="body1" color="text.secondary">
          عرض وتحليل التحاليل المختبرية
        </Typography>
      </Box>
    </Container>
  );
};

export default LabTests;
