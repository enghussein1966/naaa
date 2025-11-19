import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const CreateTrainingJob = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          إنشاء وظيفة تدريب
        </Typography>
        <Typography variant="body1" color="text.secondary">
          إنشاء وظيفة تدريب جديدة
        </Typography>
      </Box>
    </Container>
  );
};

export default CreateTrainingJob;
