from flask import Flask, request, jsonify
import boto3
import uuid
import datetime
from boto3.dynamodb.conditions import Key

app = Flask(__name__)

# Initialize DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
table = dynamodb.Table('Orders')

@app.route('/')
def home():
    return jsonify({"message": "Welcome to the Orders API"}), 200

# Create a new order
@app.route('/order', methods=['POST'])
def create_order():
    data = request.get_json()
    order_id = data.get('OrderID', str(uuid.uuid4()))
    product = data['Product']
    
    item = {
        'OrderID': order_id,
        'Product': product,
        'CustomerID': data['CustomerID'],
        'Status': data.get('Status', 'Placed'),
        'OrderDate': datetime.datetime.utcnow().isoformat(),
        'TotalAmount': data['TotalAmount']
    }
    table.put_item(Item=item)
    return jsonify({"message": "Order created", "OrderID": order_id}), 201

# Get all products in an order
@app.route('/order/<order_id>', methods=['GET'])
def get_order(order_id):
    response = table.query(KeyConditionExpression=Key('OrderID').eq(order_id))
    items = response.get('Items', [])
    if not items:
        return jsonify({"error": "Order not found"}), 404
    return jsonify(items), 200

# Update order status
@app.route('/order/<order_id>/<product>', methods=['PUT'])
def update_order(order_id, product):
    data = request.get_json()
    new_status = data['Status']
    
    table.update_item(
        Key={'OrderID': order_id, 'Product': product},
        UpdateExpression="SET #s = :val",
        ExpressionAttributeNames={'#s': 'Status'},
        ExpressionAttributeValues={':val': new_status}
    )
    return jsonify({"message": f"Order {order_id} product {product} updated to {new_status}"}), 200

# Delete an order item
@app.route('/order/<order_id>/<product>', methods=['DELETE'])
def delete_order_item(order_id, product):
    table.delete_item(Key={'OrderID': order_id, 'Product': product})
    return jsonify({"message": f"Deleted product {product} from order {order_id}"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)