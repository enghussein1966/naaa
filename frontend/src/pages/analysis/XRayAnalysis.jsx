import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const XRayAnalysis = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          تحليل الأشعة السينية
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تحليل صور الأشعة السينية
        </Typography>
      </Box>
    </Container>
  );
};

export default XRayAnalysis;
