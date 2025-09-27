#!/usr/bin/env python
# coding: utf-8

# In[1]:


get_ipython().system('pip install redis')


# ## Necessary Imports

# In[26]:


import redis
import time


# ## Setting Up the Database

# In[6]:


# Connect to Redis server
r = redis.Redis(host='localhost', port=6379)

# Clear any existing data (optional)
r.flushall()

# Create some sample data for exercises
r.set('product:123', '{"name": "T-Shirt", "price": 19.99}')
r.lpush('leaderboard', 'John:100')
r.lpush('leaderboard', 'Jane:80')
r.sadd('active_users', 'user1', 'user2', 'user3')

# Old (deprecated)
r.hmset('user:Jane', {'name': 'Jane', 'email': 'Jane@example.com'})

# New (recommended)
# r.hset('user:Jane', mapping={'name': 'Jane', 'email': 'Jane@example.com'})

r.zadd('high_scores', {'Bob': 1234, 'Charlie': 5678, 'David': 9012})
r.setbit('bitmap:visited_users', 0, 1)  # User 1 has visited
r.setbit('bitmap:visited_users', 2, 1)  # User 3 has visited

# Additional real-world data examples
r.set('inventory:item_1', 10)  # Stock count of Item 1
r.hset('product:456', 'category', 'Electronics')  # Product category
r.sadd('cart:user1', 'product:123', 'product:456')  # User 1's cart items


# ### Implementation

# In[7]:


r.set('product:789', '{"name": "Wireless Headphones", "price": 59.99}')


# ## String Datatype

# ### Store product details

# In[8]:


product_data = {'name': 'Headphones', 'price': 49.99, 'brand': 'Sony'}
r.set('product:789', json.dumps(product_data))


# ### Retrieve product price

# In[9]:


product_data = json.loads(r.get('product:123').decode())
price = float(product_data['price'])
print(f"Product 123 price: ${price}")


# ### Increment inventory count

# In[10]:


r.incr('inventory:item_1')  # Increment by 1


# ### Implementation

# In[11]:


# Update the price
product_data['price'] = 49.99

# Store the updated product back in Redis
r.set('product:123', json.dumps(product_data))

# Verify update
updated_data = json.loads(r.get('product:123').decode())
print(f"Updated product 123 price: ${updated_data['price']}")


# ## List Datatype

# ### Leaderboard

# In[12]:


r.lpush('leaderboard', 'David:9500')  # Add new score
scores = r.lrange('leaderboard', 0, 2)  # Get top 3 scores
print("Leaderboard:", [score.decode() for score in scores])


# ### Shopping cart

# In[13]:


r.lpush('cart:user2', 'product:456')  # Add product to cart
items = r.lrange('cart:user2', 0, -1)  # Get all cart items
print("User 2's cart:", [item.decode() for item in items])


# ### Recent product views
# 

# In[14]:


r.lpush('views:user1', 'product:123')  # Add viewed product
recent_views = r.lrange('views:user1', -3, -1)  # Get last 3 views
print("User 1's recent views:", [view.decode() for view in recent_views])


# ### Implementation

# In[15]:


# Add Luigi's score to the leaderboard
r.lpush('leaderboard', 'Luigi:85')

# Retrieve top 5 scores to verify
scores = r.lrange('leaderboard', 0, 4)
print("Updated Leaderboard:", [score.decode() for score in scores])


# ## Set Datatype

# ### Active users

# In[16]:


r.sadd('active_users', 'user4')  # Add new user
active_count = r.scard('active_users')  # Count active users
print("Active users:", active_count)


# ### Unique product categories

# In[17]:


categories = r.smembers('product_categories')  # Get all categories
print("Unique product categories:", [cat.decode() for cat in categories])


# ### User interests (tags)

# In[18]:


r.sadd('user:Jane:interests', 'music', 'cooking')  # Add tags to user
interests = r.smembers('user:Jane:interests')  # Get user's interests
print("Jane's interests:", [tag.decode() for tag in interests])

# Find users with common interests:
users_with_music = r.sinter('user:bob:interests', 'user:charlie:interests')
print("Users who like music:", [user.decode() for user in users_with_music])

# Remove a tag:
r.srem('user:Jane:interests', 'cooking')


# ### Implementation

# In[19]:


# Add a new category to the product_categories set
r.sadd('product_categories', 'Outdoor Gear')

# verify
categories = r.smembers('product_categories')
print("Updated product categories:", [cat.decode() for cat in categories])


# ## Hash Data Type

# ### User profiles
# 

# In[20]:


user_data = {'name': 'Bob', 'email': 'bob@example.com', 'location': 'New York'}
for field, value in user_data.items():
    r.hset('user:bob', field, value)

# Get specific user details:
location = r.hget('user:bob', 'location').decode()
print("Bob's location:", location)

# Update multiple fields:
fields_to_update = {'age': 30, 'interests': ['sports', 'travel']}
for field, value in fields_to_update.items():
    if isinstance(value, list):
        # Convert list to a string before storing in Redis
        value = json.dumps(value)
    r.hset('user:bob', field, value)


# ### Product details

# In[21]:


product_data = {
    'name': 'Laptop',
    'brand': 'Dell',
    'specs': {'CPU': 'i7-12700H', 'RAM': '16GB', 'Storage': '1TB SSD'}
}

# Store data using JSON serialization
r.hset('product:999', 'specs', json.dumps(product_data['specs']))

# Retrieve and decode nested data
specs_json = r.hget('product:999', 'specs').decode()
specs = json.loads(specs_json)

print("Laptop CPU:", specs['CPU'])


# ### Implementation

# In[22]:


# Update Bob's location and add phone_number
r.hset('user:bob', mapping={
    'location': 'Los Angeles',
    'phone_number': '323-635-7827'
})

# verify
updated_profile = r.hgetall('user:bob')
print("Updated Bob's profile:")
for field, value in updated_profile.items():
    print(f"{field.decode()}: {value.decode()}")


# ## Sorted Set Datatype

# ### Product ranking by popularity

# In[23]:


r.zincrby('product_rankings', 1, 'product:123')  # Increase rank for popular product
r.zincrby('product_rankings', 2, 'product:456')  # Increase rank for less popular product
top_products = r.zrange('product_rankings', 0, 1, withscores=True)  # Get top 2 with scores
print("Top products:", [f"{prod.decode()} ({score})" for prod, score in top_products])


# ### Leaderboard with expiry

# In[27]:


now = time.time()
r.zadd('leaderboard:week', {'John': 100}, now + 604800)# Expire in 7 days
scores = r.zrange('leaderboard:week', 0, -1, withscores=True)# Get all scores
print("Weekly leaderboard:", [f"{user.decode()} ({score})" for user, score in scores])


# ### Real-time score updates

# In[28]:


r.zincrby('game_scores', 10, 'player1')  # Update player score
current_score = r.zscore('game_scores', 'player1')
print("Player 1's current score:", current_score)


# ### Implementation

# In[29]:


# Change the rank
r.zadd('product_rankings', {'product:123': 5})

# verify
top_products = r.zrange('product_rankings', 0, -1, withscores=True)
print("Updated product rankings:", [f"{prod.decode()} ({score})" for prod, score in top_products])


# ## User Interests (Tags) with HyperLogLog

# ### Estimate unique user interests

# In[30]:


r.sadd('user:Jane:interests', 'music', 'technology', 'gaming')
r.sadd('user:bob:interests', 'sports', 'travel', 'gaming')

# Create HyperLogLog for interests
pf = r.pfadd('interests:hyperloglog', 'music', 'technology', 'gaming', 'sports', 'travel')

# Estimate unique interests count
estimated_count = r.pfcount('interests:hyperloglog')
print(f"Estimated unique interests: {estimated_count}")


# ### Implementation

# In[31]:


# Add 'fitness' to Jane's interests
r.sadd('user:Jane:interests', 'fitness')

# Add the new interest to the HyperLogLog
r.pfadd('interests:hyperloglog', 'fitness')

# Estimate unique interests count
estimated_count = r.pfcount('interests:hyperloglog')
print(f"Estimated unique interests after adding 'fitness': {estimated_count}")


# ## Bitmap String

# ### Track visited users

# In[32]:


r.setbit('bitmap:visited_users', 1, 1)  # User 2 has visited


# ### Check if a user has visited

# In[33]:


user_3_visited = r.getbit('bitmap:visited_users', 2)  # 1 = visited, 0 = not visited
print("User 3 visited:", user_3_visited)


# ### Count the number of unique visitors

# In[34]:


unique_visitors = r.bitcount('bitmap:visited_users')
print("Number of unique visitors:", unique_visitors)


# ### Implementation

# In[35]:


r.setbit('bitmap:visited_users', 4, 1)

# Check if 'user4' has visited (index 3)
user4_visited = r.getbit('bitmap:visited_users', 3)
print("User 4 visited:", user4_visited)

# verify by counting total unique visitors
unique_visitors = r.bitcount('bitmap:visited_users')
print("Number of unique visitors:", unique_visitors)


# ## Publish and Subscribe

# ### Publish a message

# In[37]:


r.publish('product_updates', 'New product: Smartwatch')


# ### Implementation

# In[38]:


# Publish a new product message
r.publish('product_updates', 'New product: 4K Smart TV')

print("Message published: New product: 4K Smart TV")


# ## Play with Geographic Data

# ### Store location

# In[39]:


r.geoadd('user_locations', (13.4127, 52.5244, 'user1'))


# ### Find nearby users
# 

# In[40]:


nearby_users = r.georadius('user_locations', 13.4127, 52.5244, radius=1000, unit='m')
print("Nearby users:", [user.decode() for user in nearby_users])


# ### Implementation

# In[41]:


# Add a new user 'user3' with coordinates (-40.7267, 74.0056)
r.geoadd('user_locations', (-40.7267, 74.0056, 'user3'))

# verify
all_users = r.zrange('user_locations', 0, -1)
print("All users in 'user_locations':", [user.decode() for user in all_users])

