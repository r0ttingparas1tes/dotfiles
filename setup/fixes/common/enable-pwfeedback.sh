#!/bin/bash
FILE=/etc/sudoers.d/pwfeedback

echo "Defaults pwfeedback" | sudo tee $FILE > /dev/null
sudo chmod 0440 $FILE

if sudo visudo -cf $FILE; then
    echo "Enabled feedback for sudo."
else
    sudo rm $FILE
    echo "Something went wrong, file removed."
fi
