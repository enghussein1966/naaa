import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const TrainingDashboard = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          لوحة التدريب
        </Typography>
        <Typography variant="body1" color="text.secondary">
          لوحة التحكم في التدريب
        </Typography>
      </Box>
    </Container>
  );
};

export default TrainingDashboard;
