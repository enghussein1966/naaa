import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const CTAnalysis = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          تحليل الأشعة المقطعية
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تحليل صور الأشعة المقطعية
        </Typography>
      </Box>
    </Container>
  );
};

export default CTAnalysis;
