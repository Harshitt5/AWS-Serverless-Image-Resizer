import boto3
import os
from PIL import Image
from io import BytesIO
import urllib.parse

s3 = boto3.client('s3')

# Lambda function
def lambda_handler(event, context):

    for record in event['Records']:

        # Get uploaded image details
        bucket = record['s3']['bucket']['name']
        key = urllib.parse.unquote_plus(
            record['s3']['object']['key']
        )

        # Download image from S3
        response = s3.get_object(
            Bucket=bucket,
            Key=key
        )

        image_data = response['Body'].read()

        # Open image
        image = Image.open(BytesIO(image_data))

        # Resize image
        image.thumbnail((300, 300))

        # Save resized image
        output = BytesIO()

        image_format = image.format or 'JPEG'
        image.save(output, format=image_format)
        output.seek(0)

        # Upload resized image
        destination_bucket = os.environ['DEST_BUCKET']

        new_key = 'resized/' + key

        s3.put_object(
            Bucket=destination_bucket,
            Key=new_key,
            Body=output,
            ContentType=response.get(
                'ContentType',
                'image/jpeg'
            )
        )

        print("Image resized successfully:", new_key)

    return {
        'statusCode': 200,
        'body': 'Image resizing completed successfully!'
    }
    