import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const Datasets = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          مجموعات البيانات
        </Typography>
        <Typography variant="body1" color="text.secondary">
          قائمة مجموعات البيانات
        </Typography>
      </Box>
    </Container>
  );
};

export default Datasets;
