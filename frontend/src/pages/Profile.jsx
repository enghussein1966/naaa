import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const Profile = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          الملف الشخصي
        </Typography>
        <Typography variant="body1" color="text.secondary">
          صفحة الملف الشخصي
        </Typography>
      </Box>
    </Container>
  );
};

export default Profile;
