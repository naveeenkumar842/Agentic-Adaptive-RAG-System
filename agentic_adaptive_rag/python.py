


# # nums = [101,104,102,201,202,203,204]
# # num_set = set(nums)
# # # print(num_set)

# # long=0
# # seq_l=[]
# # for num in num_set:
# #     if num-1 not in num_set: 
# #         #1-1 =0  not in num_set
# #         # if yes
# #         current_num=num
# #         current_len=1
# #         # seq_l=[num]
# #         while current_num+1 in num_set:
# #             # 2 in num_set
# #             #   2 c
# #             #   2 l
# #             # 3 c
# #             # 3 l
# #             # 4 c
# #             #4 l
# #             current_num+=1
# #             current_len+=1
# #             # seq_l.append(current_num)
# #     long=max(long,current_len)
# # print(long)
# # print(seq_l)
    

# def longest_consecutive_sequence(nums):
#     if not nums:
#         return []
    
#     num_set = set(nums)
#     longest = 0
#     best_sequence = []
    
#     for num in num_set:
#         if num - 1 not in num_set:
#             current_num = num
#             current_sequence = [num]
            
#             while current_num + 1 in num_set:
#                 current_num += 1
#                 current_sequence.append(current_num)
            
#             if len(current_sequence) > longest:
#                 longest = len(current_sequence)
#                 best_sequence = current_sequence
    
#     return best_sequence

# # Test
# a = [1, 3, 2, 4, 100, 200]
# print(longest_consecutive_sequence(a))  # Output: [1, 2, 3, 4]


  
# ma_l=[]
# li=[[1,2,3,4],[5,6,7,8],[9,10,11,12]]
# # print(len(li))
# for j in range(0,len(li)+1):
#     print(j)
#     ll=[]
#     for ms in li:
#         print(ms)
#         # break
#         print(ms[j])
#         ll.append(ms[j])
#     ma_l.append(ll)
# print(ma_l)
# print([num for i in li for num in i])
# print([nums for s in ma_l for nums in s])

        
        

# l=[2,4,5,6,1,9,10]

# target=19


# for i in range(0,len(l)):
#     for j in range(i+1,len(l)):
#         if l[i]+l[j]==target:
#            print(l[i],l[j])

# def two_sum(nums, target):
#     # Dictionary to store number and its index
#     num_map = {}
    
#     # Iterate through array
#     for i, num in enumerate(nums):
#         # Calculate complement needed
#         complement = target - num
        
#         # Check if complement exists in map
#         if complement in num_map:
#             # Return both indices
#             return [num_map[complement], i]
        
#         # Store current number and its index
#         num_map[num] = i
    
#     # No solution found
#     return []

# # Test
# nums = [2, 7, 11, 15]
# target = 9
# # print(two_sum(nums, target))  # Output: [0, 1]



# ls={}

# for i,j in enumerate(nums):
#     # print(i,j)
#     numss=target-j
#     # print(numss)
#     if numss in nums:
#         print(ls[numss],i)

#     ls[j]=i
# # print(ls)

# g=[1,2,3,4,5,7,9,10]
# lo=0
# seq=[]
# for m in g:
#     if m-1 not in g:
#         cur=1
#         lens=1
#         seq=[m]
#         while cur+1 in g:
#             cur+=1
#             lens+=1
    
    
#     lo=max(lo,lens)
# print(lo)


































    