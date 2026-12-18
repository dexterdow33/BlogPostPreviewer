# NH dynamicdatadump discovery report

Generated 2026-12-18T12:32:43+00:00 (offline rebuild from data/raw)

_Offline rebuild: files read from data/raw._

_Files last pulled from the General Court: 2026-12-18T08:15:22+00:00._

## LSRs.txt

one row per legislative service request / bill in the current session

- bytes: 29,605; rows: 132; sha256: 65c75dc4345f34fc
- field-count histogram: 39: 132


```
[0]=2027
[1]=0283
[2]=relative to threats or bribes to coaches, officials, and student-athletes related to the outcome of or performance in a sporting event.
[3]=S
[4]=2
[5]=0
[6]=1
[7]=0
[8]=27-0283
[9]=SB  0018
[10]=SB18
[11]=
[12]=CCP
[13]=
[14]=
[15]=
[16]=
[17]=
[18]=
[19]=
[20]=0
[21]=S10
[22]=S10
[23]=1/6/2027 12:00:00 AM
[24]=02
[25]=12/09/2026
[26]=
[27]=
[28]=0
[29]=03
[30]=S10
[31]=
[32]=
[33]=
[34]=
[35]=
[36]=0
[37]=0
[38]=
```

```
[0]=2027
[1]=0304
[2]=relative to appeals of suspensions or revocations of hotel operator licenses.
[3]=S
[4]=2
[5]=0
[6]=0
[7]=0
[8]=27-0304
[9]=SB  0025
[10]=SB25
[11]=
[12]=TAS
[13]=
[14]=
[15]=
[16]=
[17]=
[18]=
[19]=
[20]=0
[21]=S06
[22]=S06
[23]=1/6/2027 12:00:00 AM
[24]=02
[25]=12/09/2026
[26]=
[27]=
[28]=0
[29]=03
[30]=S06
[31]=
[32]=
[33]=
[34]=
[35]=
[36]=0
[37]=0
[38]=
```

## LsrsOnly.txt

sponsor rows with bill-page document id and title

- bytes: 416,447; rows: 3,147; sha256: 49f3b87153318780
- field-count histogram: 8: 3105, 1: 42


```
[0]=27-0001
[1]=8613
[2]=1
[3]=2027
[4]=Prime
[5]=
[6]=H
[7]=relative to required Holocaust and genocide study requirements for an adequate public education.
```

```
[0]=27-0002
[1]=10600
[2]=2
[3]=2027
[4]=Sponsor
[5]=
[6]=S
[7]=establishing a temporary moratorium on data centers. 
```

## Docket.txt

docket actions (one row per action)

- bytes: 18,379; rows: 136; sha256: 45d1e419c863f647
- field-count histogram: 7: 136


```
[0]=2027
[1]=0336
[2]=12/2/2026 12:19:38 PM
[3]=SR2
[4]=S
[5]=Introduced and Adopted, VV; 12/02/2026;  SJ 1
[6]=12/2/2026 12:19:38 PM
```

```
[0]=2027
[1]=0337
[2]=12/2/2026 12:19:45 PM
[3]=SR3
[4]=S
[5]=Introduced and Adopted, VV; 12/02/2026;  SJ 1
[6]=12/2/2026 12:19:45 PM
```

## LsrSponsors.txt

sponsors in sequence, with prime flag

- bytes: 44,209; rows: 2,362; sha256: eb6d6f40681be949
- field-count histogram: 5: 2362


```
[0]=2027
[1]=899
[2]=6
[3]=35
[4]=0
```

```
[0]=2027
[1]=586
[2]=6
[3]=35
[4]=0
```

## legislators.txt

legislator roster

- bytes: 24,956; rows: 237; sha256: 9df69e7a6a7b62f8
- field-count histogram: 15: 237


```
[0]=678
[1]=Bixby
[2]=Peter
[3]=W
[4]=H
[5]=4077
[6]=9
[7]=13
[8]=D
[9]=State House-House Member Mail
[10]=107 North Main Street
[11]=Concord
[12]=NH
[13]=03301
[14]=Peter.Bixby@gc.nh.gov
```

```
[0]=679
[1]=Booras
[2]=Efstathia
[3]=S
[4]=H
[5]=5035
[6]=6
[7]=8
[8]=D
[9]=State House-House Member Mail
[10]=107 North Main Street
[11]=Concord
[12]=NH
[13]=03301
[14]=Efstathia.Booras@gc.nh.gov
```

## RollCallSummary.txt

roll-call tallies

- bytes: 263; rows: 1; sha256: 88a8fbf2b922403f
- field-count histogram: 15: 1


```
[0]=2027
[1]=S
[2]=1
[3]=12/2/2026 12:00:00 AM
[4]=SR1
[5]=15
[6]=8
[7]=23
[8]=0
[9]=
[10]=
[11]=Proposed Amendment to Senate Rule 3-3
[12]= RESOLVED, that the Rules of the 2025-2026 Session be adopted as the Rules of the 2027-2028 Session, with the changes which have been provid
[13]=
[14]=12/3/2026 4:18:32 PM
```

## RollCallHistory.txt

per-legislator roll-call votes

- bytes: 1,208; rows: 24; sha256: f5ae2387072c4e12
- field-count histogram: 8: 24


```
[0]=2027
[1]=S
[2]=1
[3]=209076
[4]=35
[5]=SR1
[6]=Nay
[7]=12/3/2026 4:18:32 PM
```

```
[0]=2027
[1]=S
[2]=1
[3]=209091
[4]=43
[5]=SR1
[6]=Yea
[7]=12/3/2026 4:18:32 PM
```

## Committees.txt

committee codes and names

- bytes: 2,496; rows: 56; sha256: 898c3486fbded01c
- field-count histogram: 3: 56


```
[0]=H05
[1]=Education
[2]=EDUCATION
```

```
[0]=H06
[1]=Environment and Agriculture
[2]=E&A
```


## Parse: legislators.txt

{"lines": 237, "records": 237, "expected_fields": 15, "joined": 0, "irregular": 0}


## Parse: LSRs.txt

{"lines": 132, "records": 132, "expected_fields": 39, "joined": 0, "irregular": 0}

Session years: {'2027': 132}


## Parse: LsrsOnly.txt

{"lines": 3147, "records": 3105, "expected_fields": 8, "joined": 37, "irregular": 0}


## Parse: Docket.txt

{"lines": 136, "records": 136, "expected_fields": 7, "joined": 0, "irregular": 0}

Session years: {'2027': 136}


### Most common docket action patterns

```
    13  To Be Introduced <date> and referred to Judiciary
    10  To Be Introduced <date> and Referred to Executive Departments and Administration; SJ <n>
     9  To Be Introduced <date> and Referred to Judiciary; SJ <n>
     9  To Be Introduced <date> and referred to Criminal Justice and Public Safety
     7  To Be Introduced <date> and Referred to Health and Human Services; SJ <n>
     7  To Be Introduced <date> and Referred to Commerce; SJ <n>
     6  To Be Introduced <date> and Referred to Election Law and Municipal Affairs; SJ <n>
     5  Introduced and Adopted VV <date> HJ <n> P. <n>
     5  To Be Introduced <date> and Referred to Finance; SJ <n>
     5  To Be Introduced <date> and referred to Commerce and Consumer Affairs
     5  To Be Introduced <date> and referred to Municipal and County Government
     5  To Be Introduced <date> and referred to Executive Departments and Administration
     4  Introduced and Adopted, VV; <date>; SJ <n>
     4  To Be Introduced <date> and referred to Election Law
     4  To Be Introduced <date> and referred to Resources, Recreation and Development
     3  To Be Introduced <date> and Referred to Energy and Natural Resources; SJ <n>
     3  To Be Introduced <date> and Referred to Ways and Means; SJ <n>
     3  To Be Introduced <date> and referred to Housing
     3  To Be Introduced <date> and referred to Environment and Agriculture
     3  To Be Introduced <date> and referred to Education Policy and Administration
     3  To Be Introduced <date> and referred to Ways and Means
     2  To Be Introduced <date> and referred to Health, Human Services and Elderly Affairs
     2  To Be Introduced <date> and referred to Science, Technology and Energy
     2  To Be Introduced <date> and referred to Public Works and Highways
     2  To Be Introduced <date> and referred to Transportation
     1  Introduced, <date>; SJ <n>
     1  Sen. Abbas Moved to divide the Question with the First Vote on the proposed amendment to Senate Rule <n>-<n> and the Second Vote on the adop
     1  Proposed Amendment to Senate Rule <n>-<n>; Adopted; RC 15Y-8N, <date>; SJ <n>
     1  Adoption of the Rules of the <n>-<n> Session as the Rules of the <n>-<n> Session and the remainder of the proposed amendment to the Senate R
     1  The Chair ruled the Question Divisible; <date>; SJ <n>
     1  To Be Introduced <date> and Referred to Housing and Childcare; SJ <n>
     1  To Be Introduced <date> and Referred to Education; SJ <n>
     1  To Be Introduced <date> and Referred to Transportation; SJ <n>
     1  To Be Introduced <date> and referred to Labor, Industrial and Rehabilitative Services
     1  To Be Introduced <date> and referred to Fish and Game and Marine Resources
     1  To Be Introduced <date> and referred to Legislative Administration
     1  To Be Introduced <date> and referred to State-Federal Relations and Veterans Affairs
```


## Parse: LsrSponsors.txt

{"lines": 2362, "records": 2362, "expected_fields": 5, "joined": 0, "irregular": 0}


## Parse: RollCallSummary.txt

{"lines": 1, "records": 1, "expected_fields": 15, "joined": 0, "irregular": 0}


## Parse: RollCallHistory.txt

Distinct vote values: {'Nay': 8, 'Yea': 15, '': 1}


## Emitted data/nh_bills_2027.json: 132 bills; {"in_committee": 122, "passed_chamber": 9, "unknown": 1}


## Archived nh_bills_2025.json: not in the current dump; saved copy as of 2026-12-15 kept.


## Archived nh_bills_2026.json: not in the current dump; saved copy as of 2026-12-15 kept.
