import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const TrainingJobDetails = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          تفاصيل وظيفة التدريب
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تفاصيل وظيفة التدريب
        </Typography>
      </Box>
    </Container>
  );
};

export default TrainingJobDetails;
