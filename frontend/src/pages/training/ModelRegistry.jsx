import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const ModelRegistry = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          سجل النماذج
        </Typography>
        <Typography variant="body1" color="text.secondary">
          سجل النماذج المدربة
        </Typography>
      </Box>
    </Container>
  );
};

export default ModelRegistry;
