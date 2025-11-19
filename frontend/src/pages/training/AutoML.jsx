import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const AutoML = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          AutoML
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تجارب AutoML التلقائية
        </Typography>
      </Box>
    </Container>
  );
};

export default AutoML;
