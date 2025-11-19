import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const TrainingJobs = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          وظائف التدريب
        </Typography>
        <Typography variant="body1" color="text.secondary">
          قائمة وظائف التدريب
        </Typography>
      </Box>
    </Container>
  );
};

export default TrainingJobs;
