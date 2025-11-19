import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const UltrasoundAnalysis = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          تحليل الموجات فوق الصوتية
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تحليل صور الموجات فوق الصوتية
        </Typography>
      </Box>
    </Container>
  );
};

export default UltrasoundAnalysis;
