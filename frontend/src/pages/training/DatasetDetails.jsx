import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const DatasetDetails = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          تفاصيل مجموعة البيانات
        </Typography>
        <Typography variant="body1" color="text.secondary">
          تفاصيل مجموعة البيانات
        </Typography>
      </Box>
    </Container>
  );
};

export default DatasetDetails;
