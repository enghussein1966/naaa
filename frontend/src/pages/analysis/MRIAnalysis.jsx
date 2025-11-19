import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const MRIAnalysis = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          تحليل الرنين المغناطيسي
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تحليل صور الرنين المغناطيسي
        </Typography>
      </Box>
    </Container>
  );
};

export default MRIAnalysis;
