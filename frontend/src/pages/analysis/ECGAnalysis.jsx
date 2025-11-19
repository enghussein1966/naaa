import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const ECGAnalysis = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          تحليل تخطيط القلب
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تحليل إشارات تخطيط القلب
        </Typography>
      </Box>
    </Container>
  );
};

export default ECGAnalysis;
