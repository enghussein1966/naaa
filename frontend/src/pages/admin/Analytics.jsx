import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const Analytics = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          التحليلات
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تحليلات النظام
        </Typography>
      </Box>
    </Container>
  );
};

export default Analytics;
