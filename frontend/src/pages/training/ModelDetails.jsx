import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const ModelDetails = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          تفاصيل النموذج
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تفاصيل النموذج
        </Typography>
      </Box>
    </Container>
  );
};

export default ModelDetails;
